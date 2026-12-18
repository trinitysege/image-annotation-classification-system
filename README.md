# Image Annotation and Classification Quality Assurance System


> **Portfolio directory:** [View the complete AI & Data Work Portfolio](https://github.com/trinitysege/python-data-annotation-validation-tool/blob/main/EMPLOYER_PORTFOLIO.md) for all 12 demonstrations, role mapping and live app links.

A Python portfolio project demonstrating image-level classification, object-level bounding-box annotation, dataset preparation and annotation quality checks.

![Synthetic fruit image dataset preview](docs/sample_dataset_preview.png)

> **Important:** This is an annotation workflow and validator, not an image-recognition or machine-learning model. It does not predict what appears in an image. A person assigns and reviews labels and bounding boxes; the Python application checks metadata, schema rules and coordinate validity.

## Features

- Scans a folder of images and reads dimensions with Pillow.
- Generates separate CSV templates for image classification and object bounding boxes.
- Supports configurable image labels and object categories.
- Uses normalized `xywh` bounding boxes (values from 0 to 1).
- Detects missing and duplicate IDs, missing files, unsafe file paths, unreadable images, dimension mismatches, invalid categories, invalid dataset splits and malformed review flags.
- Checks that bounding boxes have positive dimensions and remain within image boundaries.
- Flags `no_object` images that contain boxes and object-labelled images that have no object rows.
- Produces CSV, JSON and Markdown quality reports.
- Includes synthetic sample images, sample annotations, unit tests and a GitHub Actions workflow.

## Project structure

```text
image-annotation-classification-system/
├── .github/workflows/tests.yml
├── image_annotator/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── config.py
│   ├── io_utils.py
│   ├── pipeline.py
│   ├── report.py
│   ├── templates.py
│   └── validation.py
├── config/
│   ├── guidelines.json
│   └── labels.json
├── data/
│   ├── README.md                 # Dataset provenance and use notes
│   ├── images/                    # Synthetic demonstration images
│   ├── annotations/
│   │   ├── image_labels.csv
│   │   └── object_annotations.csv
│   └── output/
├── docs/
│   ├── sample_dataset_preview.png
│   ├── annotation_guidelines.md
│   └── project_walkthrough.md
├── scripts/
│   └── generate_demo_images.py
├── tests/
│   ├── test_config.py
│   ├── test_templates.py
│   └── test_validation.py
├── .gitignore
├── LICENSE
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.10 or later
- Pillow (image metadata and image verification)

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

## Run the supplied demonstration

From the repository root:

```bash
python -m image_annotator validate
```

The default command validates:

- `data/annotations/image_labels.csv`
- `data/annotations/object_annotations.csv`
- images in `data/images/`

Reports are written to `data/output/`:

- `summary.md` — readable overview of the dataset and issues.
- `summary.json` — machine-readable metrics.
- `validation_issues.csv` — row-level validation findings.

The sample dataset uses synthetic illustrations of fruit. Labels and boxes are illustrative examples, not a professionally ground-truthed benchmark.

## Prepare templates for your own images

1. Copy your permitted image files into `data/images/` (or choose another directory).
2. Generate templates:

```bash
python -m image_annotator prepare --images-dir data/images --annotations-dir data/annotations --split unassigned
```

This creates:

- `image_labels_template.csv` — one row for each image.
- `object_annotations_template.csv` — a blank table to receive one row per object.

Fill in the two CSV files using the annotation guidelines. Rename them to `image_labels.csv` and `object_annotations.csv`, or pass their paths explicitly to the validator.

To regenerate existing templates intentionally, add `--overwrite`.

## CSV formats

### `image_labels.csv`

```csv
image_id,file_name,image_width,image_height,split,image_label,annotator,reviewed,notes
apple_001,apple_001.png,320,240,train,apple,reviewer_01,no,Sample annotation
```

### `object_annotations.csv`

```csv
image_id,file_name,image_width,image_height,object_id,category,bbox_x,bbox_y,bbox_width,bbox_height,annotator,reviewed,notes
apple_001,apple_001.png,320,240,apple_001_obj_01,apple,0.275,0.183,0.444,0.621,reviewer_01,no,Sample box
```

Bounding boxes use normalized `xywh`: x/y are the top-left corner; width/height are box dimensions. Each coordinate is divided by image width or height as appropriate.

## Validate your own annotations

```bash
python -m image_annotator validate --image-labels data/annotations/image_labels.csv --objects data/annotations/object_annotations.csv --images-dir data/images --output-dir data/output
```

Exit codes: `0` means no validation errors (warnings may remain); `1` means validation errors were found; `2` means the command could not run due to an input/configuration error.

## Run automated tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the test suite and the sample validation command when changes are pushed or a pull request is opened.

## Responsible use and limitations

Only use images you have permission to process and share. Do not commit private, sensitive or personally identifying images. The validator can check whether a box is mathematically valid, but cannot verify that it encloses the correct object. Human review against the visual image and written annotation policy remains essential.

See `docs/annotation_guidelines.md` and `docs/project_walkthrough.md` for additional detail.

## License

MIT License. Replace `Your Name` in `LICENSE` and `pyproject.toml` before publishing if you want your preferred author name recorded.

## Interactive browser demo

Launch the Image Annotation QA Studio to view sample images, assign image-level classes, adjust normalized bounding-box coordinates, preview the overlay, see boundary checks and export object-annotation CSV.

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown in the terminal (usually http://localhost:8501). The app performs manual annotation and basic coordinate validation; it does not automatically detect objects or prove a box surrounds the correct object. A public browser demo is now available below; the local setup instructions remain available for running the application on your own machine.


## Public browser deployment (Streamlit Community Cloud)

[![Deploy to Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=trinitysege%2Fimage-annotation-classification-system&branch=main&mainModule=app.py)

**Deployment configuration**

- Repository: `trinitysege/image-annotation-classification-system`
- Branch: `main`
- App entry point: `app.py`
- Dependencies: `requirements.txt`

Select **Deploy** using the button above, sign in to Streamlit Community Cloud, authorize GitHub access if requested, and wait for the app health check to complete. Streamlit will assign the public app URL. Add that verified URL to this README's demo link once deployment succeeds. The button starts deployment; it is not itself a live demo URL.


## Live public demo

**[Open Image Annotation and Classification Quality Assurance System](https://trinitysege-image-annotation-classification-system-app-xlgvba.streamlit.app/)**

This interactive application is hosted on Streamlit Community Cloud. The source code, setup instructions, sample data and tests are available in this repository.
