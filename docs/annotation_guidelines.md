# Image Annotation Guidelines

## 1. Purpose

This project demonstrates a structured workflow for image-level classification and object-level bounding-box annotation. It uses small synthetic fruit illustrations so the examples can be shared without collecting personal or copyrighted photographs.

## 2. Image-level classification

Assign exactly one primary label to each image using `image_labels.csv`:

- `apple`: the primary visible subject is an apple.
- `banana`: the primary visible subject is a banana.
- `orange`: the primary visible subject is an orange.
- `no_object`: no target object is visible.
- `uncertain`: the image is ambiguous, too unclear, or cannot be reliably classified.

For an image with several target objects, choose the most visually prominent subject as the image-level label and annotate every visible target object in `object_annotations.csv`.

## 3. Object-level bounding boxes

Create one row in `object_annotations.csv` for each target object. Use the tightest practical rectangle around the visible object, including parts such as leaves or stems when they are visibly attached to the fruit. Do not include large areas of unrelated background.

Coordinates use normalized `xywh` format:

- `bbox_x`: left edge divided by image width.
- `bbox_y`: top edge divided by image height.
- `bbox_width`: box width divided by image width.
- `bbox_height`: box height divided by image height.

Every value must be between 0 and 1. Width and height must be greater than zero, and `x + width` and `y + height` must not exceed 1.

Example: `0.25, 0.20, 0.40, 0.50` means a box beginning one-quarter across and one-fifth down the image, spanning 40% of the image width and 50% of its height.

## 4. Uncertain and negative images

Use `uncertain` when a target class cannot be selected confidently. Use `no_object` only when none of the target objects is present. A `no_object` image should have no bounding-box rows.

## 5. Review fields

- `annotator`: a consistent reviewer or annotator identifier, not a person's private information.
- `reviewed`: `yes` only after a human has checked the label or box against the image and guidelines; otherwise use `no`.
- `notes`: record ambiguity, occlusion, image quality concerns or reasons for a correction.

## 6. Important limitation

The validator checks file availability, metadata consistency, allowed categories, required values and box geometry. It cannot decide whether a class is semantically correct or whether a box tightly surrounds the object. Those checks require human visual review.
