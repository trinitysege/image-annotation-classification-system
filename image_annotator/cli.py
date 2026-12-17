"""Command-line interface for image annotation workflows."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import load_config
from .pipeline import run_validation
from .templates import create_templates


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="image-annotator",
        description="Prepare and validate image classification and bounding-box annotations.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser("prepare", help="Scan images and create blank CSV annotation templates.")
    prepare.add_argument("--images-dir", default="data/images")
    prepare.add_argument("--annotations-dir", default="data/annotations")
    prepare.add_argument("--split", default="unassigned", choices=["train", "validation", "test", "unassigned"])
    prepare.add_argument("--overwrite", action="store_true", help="Replace template files if they already exist.")

    validate = subparsers.add_parser("validate", help="Validate annotations and write quality reports.")
    validate.add_argument("--image-labels", default="data/annotations/image_labels.csv")
    validate.add_argument("--objects", default="data/annotations/object_annotations.csv")
    validate.add_argument("--images-dir", default="data/images")
    validate.add_argument("--config", default="config/labels.json")
    validate.add_argument("--output-dir", default="data/output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            image_path, object_path = create_templates(
                args.images_dir, args.annotations_dir, args.split, args.overwrite
            )
            print(f"Created image-level template: {image_path}")
            print(f"Created object-level template: {object_path}")
            return 0

        config = load_config(args.config)
        summary = run_validation(
            args.image_labels, args.objects, args.images_dir, args.output_dir, config
        )
        print(json.dumps(summary, indent=2))
        print(f"Reports written to: {Path(args.output_dir).resolve()}")
        return 0 if summary["validation_passed"] else 1
    except (FileNotFoundError, FileExistsError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
