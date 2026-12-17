"""Validate image-level labels and object bounding-box annotations."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .io_utils import get_image_size


def _issue(scope: str, row_number: int, image_id: str, code: str, severity: str, message: str) -> dict[str, object]:
    return {
        "scope": scope,
        "row_number": row_number,
        "image_id": image_id,
        "code": code,
        "severity": severity,
        "message": message,
    }


def _as_int(value: str, field: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be a whole number.") from exc


def _as_float(value: str, field: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be a number.") from exc


def validate_annotations(
    image_rows: list[dict[str, str]],
    object_rows: list[dict[str, str]],
    images_dir: str | Path,
    config: dict[str, Any],
) -> list[dict[str, object]]:
    """Return validation issues. Bounding boxes use normalized 0..1 coordinates."""
    issues: list[dict[str, object]] = []
    image_root = Path(images_dir)
    image_labels = set(config["image_labels"])
    object_labels = set(config["object_labels"])
    valid_splits = set(config.get("splits", ["train", "validation", "test", "unassigned"]))
    image_by_id: dict[str, dict[str, str]] = {}
    image_id_counts = Counter((row.get("image_id") or "").strip() for row in image_rows)

    for index, row in enumerate(image_rows, start=2):
        image_id = (row.get("image_id") or "").strip()
        file_name = (row.get("file_name") or "").strip()
        if not image_id:
            issues.append(_issue("image", index, image_id, "missing_image_id", "error", "Image ID is required."))
        elif image_id_counts[image_id] > 1:
            issues.append(_issue("image", index, image_id, "duplicate_image_id", "error", f"Image ID '{image_id}' appears more than once."))
        if image_id:
            image_by_id[image_id] = row

        if not file_name:
            issues.append(_issue("image", index, image_id, "missing_file_name", "error", "File name is required."))
            continue
        # Only allow paths within the configured image directory.
        candidate = (image_root / file_name).resolve()
        if image_root.resolve() not in candidate.parents:
            issues.append(_issue("image", index, image_id, "unsafe_image_path", "error", "Image path must refer to a file inside the images directory."))
            continue
        if not candidate.is_file():
            issues.append(_issue("image", index, image_id, "image_not_found", "error", f"Image file '{file_name}' was not found."))
        else:
            try:
                actual_width, actual_height = get_image_size(candidate)
                declared_width = _as_int(row.get("image_width", ""), "image_width")
                declared_height = _as_int(row.get("image_height", ""), "image_height")
                if (actual_width, actual_height) != (declared_width, declared_height):
                    issues.append(_issue("image", index, image_id, "dimension_mismatch", "error", f"Declared dimensions {declared_width}x{declared_height} do not match image dimensions {actual_width}x{actual_height}."))
            except ValueError as exc:
                issues.append(_issue("image", index, image_id, "invalid_image_dimensions", "error", str(exc)))

        label = (row.get("image_label") or "").strip()
        if label not in image_labels:
            issues.append(_issue("image", index, image_id, "invalid_image_label", "error", f"Image label '{label}' is not an approved label."))
        split = (row.get("split") or "").strip()
        if split not in valid_splits:
            issues.append(_issue("image", index, image_id, "invalid_split", "error", f"Split '{split}' is not one of: {', '.join(sorted(valid_splits))}."))
        reviewed = (row.get("reviewed") or "").strip().lower()
        if reviewed not in {"yes", "no"}:
            issues.append(_issue("image", index, image_id, "invalid_reviewed_value", "error", "reviewed must be 'yes' or 'no'."))
        if reviewed == "yes" and not (row.get("annotator") or "").strip():
            issues.append(_issue("image", index, image_id, "missing_annotator", "error", "An annotator ID is required when reviewed is yes."))
        if reviewed == "no":
            issues.append(_issue("image", index, image_id, "image_review_pending", "warning", "Image-level label has not been marked as reviewed."))

    object_id_counts: Counter[tuple[str, str]] = Counter(
        ((row.get("image_id") or "").strip(), (row.get("object_id") or "").strip())
        for row in object_rows
        if (row.get("image_id") or "").strip() and (row.get("object_id") or "").strip()
    )
    objects_by_image: dict[str, list[dict[str, str]]] = defaultdict(list)

    for index, row in enumerate(object_rows, start=2):
        image_id = (row.get("image_id") or "").strip()
        object_id = (row.get("object_id") or "").strip()
        objects_by_image[image_id].append(row)
        if image_id not in image_by_id:
            issues.append(_issue("object", index, image_id, "unknown_image_id", "error", "Object annotation refers to an image ID missing from image_labels.csv."))
        if not object_id:
            issues.append(_issue("object", index, image_id, "missing_object_id", "error", "Object ID is required."))
        elif object_id_counts[(image_id, object_id)] > 1:
            issues.append(_issue("object", index, image_id, "duplicate_object_id", "error", f"Object ID '{object_id}' is duplicated for this image."))

        category = (row.get("category") or "").strip()
        if category not in object_labels:
            issues.append(_issue("object", index, image_id, "invalid_object_category", "error", f"Category '{category}' is not an approved object label."))

        reference = image_by_id.get(image_id)
        if reference:
            if (row.get("file_name") or "").strip() != (reference.get("file_name") or "").strip():
                issues.append(_issue("object", index, image_id, "object_file_mismatch", "error", "Object file_name does not match the image-level record."))
            for field in ("image_width", "image_height"):
                if (row.get(field) or "").strip() != (reference.get(field) or "").strip():
                    issues.append(_issue("object", index, image_id, "object_dimension_mismatch", "error", f"Object {field} does not match the image-level record."))

        coordinates: dict[str, float] = {}
        for field in ("bbox_x", "bbox_y", "bbox_width", "bbox_height"):
            try:
                coordinates[field] = _as_float((row.get(field) or "").strip(), field)
            except ValueError as exc:
                issues.append(_issue("object", index, image_id, "invalid_bbox_value", "error", str(exc)))
        if len(coordinates) == 4:
            x, y = coordinates["bbox_x"], coordinates["bbox_y"]
            width, height = coordinates["bbox_width"], coordinates["bbox_height"]
            if not (0 <= x <= 1 and 0 <= y <= 1 and width > 0 and height > 0 and x + width <= 1 + 1e-9 and y + height <= 1 + 1e-9):
                issues.append(_issue("object", index, image_id, "bbox_out_of_bounds", "error", "Bounding box must have positive size and remain within normalized image boundaries (0 to 1)."))

        reviewed = (row.get("reviewed") or "").strip().lower()
        if reviewed not in {"yes", "no"}:
            issues.append(_issue("object", index, image_id, "invalid_reviewed_value", "error", "reviewed must be 'yes' or 'no'."))
        if reviewed == "yes" and not (row.get("annotator") or "").strip():
            issues.append(_issue("object", index, image_id, "missing_annotator", "error", "An annotator ID is required when reviewed is yes."))
        if reviewed == "no":
            issues.append(_issue("object", index, image_id, "object_review_pending", "warning", "Object annotation has not been marked as reviewed."))

    for image_id, row in image_by_id.items():
        image_label = (row.get("image_label") or "").strip()
        has_objects = bool(objects_by_image.get(image_id))
        if image_label == config.get("no_object_image_label", "no_object") and has_objects:
            issues.append(_issue("image", 0, image_id, "no_object_has_boxes", "error", "Image is labelled no_object but has object bounding boxes."))
        elif image_label != config.get("no_object_image_label", "no_object") and not has_objects:
            issues.append(_issue("image", 0, image_id, "missing_object_annotations", "warning", "Image has an object class label but no object bounding boxes."))

    return issues
