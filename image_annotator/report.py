"""Build JSON, CSV and Markdown quality reports."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from .io_utils import write_csv


def build_summary(image_rows: list[dict[str, str]], object_rows: list[dict[str, str]], issues: list[dict[str, object]]) -> dict[str, Any]:
    image_counts = Counter((row.get("image_label") or "(blank)").strip() or "(blank)" for row in image_rows)
    object_counts = Counter((row.get("category") or "(blank)").strip() or "(blank)" for row in object_rows)
    review_pending_images = sum((row.get("reviewed") or "").strip().lower() != "yes" for row in image_rows)
    review_pending_objects = sum((row.get("reviewed") or "").strip().lower() != "yes" for row in object_rows)
    error_count = sum(issue.get("severity") == "error" for issue in issues)
    warning_count = sum(issue.get("severity") == "warning" for issue in issues)
    return {
        "total_images": len(image_rows),
        "total_object_annotations": len(object_rows),
        "image_labels": dict(sorted(image_counts.items())),
        "object_categories": dict(sorted(object_counts.items())),
        "images_pending_review": review_pending_images,
        "objects_pending_review": review_pending_objects,
        "errors": error_count,
        "warnings": warning_count,
        "validation_passed": error_count == 0,
    }


def write_reports(
    output_dir: str | Path,
    image_rows: list[dict[str, str]],
    object_rows: list[dict[str, str]],
    issues: list[dict[str, object]],
) -> dict[str, Any]:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    summary = build_summary(image_rows, object_rows, issues)
    (destination / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    issue_fields = ["scope", "row_number", "image_id", "code", "severity", "message"]
    write_csv(destination / "validation_issues.csv", issues, issue_fields)

    lines = [
        "# Image Annotation and Classification Quality Report",
        "",
        f"- **Images:** {summary['total_images']}",
        f"- **Object annotations:** {summary['total_object_annotations']}",
        f"- **Validation passed (no errors):** {'Yes' if summary['validation_passed'] else 'No'}",
        f"- **Errors:** {summary['errors']}",
        f"- **Warnings:** {summary['warnings']}",
        f"- **Images pending review:** {summary['images_pending_review']}",
        f"- **Objects pending review:** {summary['objects_pending_review']}",
        "",
        "## Image-level labels",
        "",
        "| Label | Count |",
        "|---|---:|",
    ]
    lines.extend(f"| {label} | {count} |" for label, count in summary["image_labels"].items())
    lines.extend(["", "## Object categories", "", "| Category | Count |", "|---|---:|"])
    lines.extend(f"| {label} | {count} |" for label, count in summary["object_categories"].items())
    lines.extend(["", "## Validation issues", ""])
    if issues:
        lines.extend(f"- **{issue['severity'].upper()} — {issue['code']} ({issue['image_id'] or 'no image ID'}):** {issue['message']}" for issue in issues)
    else:
        lines.append("No validation issues found.")
    lines.extend(["", "> This report checks annotation structure and guideline compliance. It does not determine whether the assigned class or bounding box is semantically correct; human review is required.", ""])
    (destination / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    return summary
