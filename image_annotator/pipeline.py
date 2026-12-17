"""End-to-end annotation validation workflow."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .io_utils import read_csv
from .report import write_reports
from .validation import validate_annotations


def run_validation(
    image_labels_path: str | Path,
    object_annotations_path: str | Path,
    images_dir: str | Path,
    output_dir: str | Path,
    config: dict[str, Any],
) -> dict[str, Any]:
    image_rows = read_csv(image_labels_path)
    object_rows = read_csv(object_annotations_path)
    issues = validate_annotations(image_rows, object_rows, images_dir, config)
    return write_reports(output_dir, image_rows, object_rows, issues)
