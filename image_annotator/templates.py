"""Generate blank annotation CSV templates from an image directory."""

from __future__ import annotations

from pathlib import Path

from .io_utils import IMAGE_EXTENSIONS, get_image_size, write_csv

IMAGE_LABEL_FIELDS = [
    "image_id", "file_name", "image_width", "image_height", "split",
    "image_label", "annotator", "reviewed", "notes",
]
OBJECT_FIELDS = [
    "image_id", "file_name", "image_width", "image_height", "object_id",
    "category", "bbox_x", "bbox_y", "bbox_width", "bbox_height",
    "annotator", "reviewed", "notes",
]


def create_templates(
    images_dir: str | Path,
    annotations_dir: str | Path,
    split: str = "unassigned",
    overwrite: bool = False,
) -> tuple[Path, Path]:
    """Scan images and create image-level and object-level CSV templates."""
    source = Path(images_dir)
    destination = Path(annotations_dir)
    if not source.is_dir():
        raise FileNotFoundError(f"Images directory does not exist: {source}")

    image_rows: list[dict[str, object]] = []
    for image_path in sorted(source.iterdir()):
        if not image_path.is_file() or image_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        width, height = get_image_size(image_path)
        image_rows.append({
            "image_id": image_path.stem,
            "file_name": image_path.name,
            "image_width": width,
            "image_height": height,
            "split": split,
            "image_label": "",
            "annotator": "",
            "reviewed": "no",
            "notes": "",
        })

    if not image_rows:
        raise ValueError(f"No supported image files found in {source}")

    image_csv = destination / "image_labels_template.csv"
    object_csv = destination / "object_annotations_template.csv"
    for path in (image_csv, object_csv):
        if path.exists() and not overwrite:
            raise FileExistsError(f"Refusing to overwrite existing file: {path}. Use --overwrite.")

    write_csv(image_csv, image_rows, IMAGE_LABEL_FIELDS)
    write_csv(object_csv, [], OBJECT_FIELDS)
    return image_csv, object_csv
