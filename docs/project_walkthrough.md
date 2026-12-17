# Project Walkthrough

## What the project demonstrates

This repository separates two common computer-vision annotation tasks:

1. Image classification: assign one primary class to each image.
2. Object detection annotation: assign a class and normalized bounding box to each visible target object.

## Workflow

1. Put image files in `data/images/`.
2. Run `python -m image_annotator prepare` to inspect supported image files and generate two CSV templates.
3. Open `image_labels_template.csv` and assign one image-level label per image.
4. Open `object_annotations_template.csv` and add one row for every visible target object, with normalized `xywh` coordinates.
5. Rename the completed templates to `image_labels.csv` and `object_annotations.csv` in `data/annotations/`.
6. Run `python -m image_annotator validate`.
7. Review `summary.md`, `summary.json` and `validation_issues.csv` in `data/output/`.

## Interview explanation

"I built a Python workflow that supports both image classification and object-level bounding-box annotation. It scans an image folder, reads image dimensions, prepares separate CSV templates for image labels and object boxes, and validates the completed annotations against configurable categories and coordinate rules. It generates structured QA reports to help identify missing labels, duplicate IDs, image-dimension mismatches and invalid bounding boxes. The tool checks annotation structure; a human reviewer is still responsible for visual correctness."

## Demonstration advice

- Run the validator on the supplied sample annotations.
- Open a sample image and explain its image-level label.
- Explain how normalized bounding-box coordinates remain independent of image resolution.
- Deliberately change a box so it extends beyond 1.0 and rerun validation to show error detection.
- Change a `reviewed` value to `yes` only after you have personally checked the corresponding image and annotation.
