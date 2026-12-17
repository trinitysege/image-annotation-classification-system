import tempfile
import unittest
from pathlib import Path

from PIL import Image

from image_annotator.config import load_config
from image_annotator.validation import validate_annotations


CONFIG = load_config(Path(__file__).parents[1] / "config" / "labels.json")


def image_row(**overrides):
    row = {
        "image_id": "img_001", "file_name": "img_001.png",
        "image_width": "100", "image_height": "80", "split": "train",
        "image_label": "apple", "annotator": "reviewer_01", "reviewed": "yes", "notes": "",
    }
    row.update(overrides)
    return row


def object_row(**overrides):
    row = {
        "image_id": "img_001", "file_name": "img_001.png",
        "image_width": "100", "image_height": "80", "object_id": "obj_001",
        "category": "apple", "bbox_x": "0.1", "bbox_y": "0.1",
        "bbox_width": "0.5", "bbox_height": "0.5", "annotator": "reviewer_01",
        "reviewed": "yes", "notes": "",
    }
    row.update(overrides)
    return row


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.images = Path(self.tmp.name)
        Image.new("RGB", (100, 80), "white").save(self.images / "img_001.png")

    def tearDown(self):
        self.tmp.cleanup()

    def validate(self, images=None, objects=None):
        return validate_annotations([image_row()] if images is None else images, [object_row()] if objects is None else objects, self.images, CONFIG)

    def test_valid_rows_have_no_errors_or_warnings(self):
        issues = self.validate()
        self.assertEqual([], issues)

    def test_out_of_bounds_box_is_rejected(self):
        issues = self.validate(objects=[object_row(bbox_x="0.9", bbox_width="0.2")])
        self.assertIn("bbox_out_of_bounds", [item["code"] for item in issues])

    def test_unknown_category_is_rejected(self):
        issues = self.validate(objects=[object_row(category="spaceship")])
        self.assertIn("invalid_object_category", [item["code"] for item in issues])

    def test_dimension_mismatch_is_rejected(self):
        issues = self.validate(images=[image_row(image_width="99")])
        self.assertIn("dimension_mismatch", [item["code"] for item in issues])

    def test_duplicate_image_ids_are_rejected(self):
        issues = self.validate(images=[image_row(), image_row(file_name="img_001.png")])
        self.assertIn("duplicate_image_id", [item["code"] for item in issues])

    def test_missing_image_file_is_rejected(self):
        issues = self.validate(images=[image_row(file_name="missing.png")], objects=[])
        self.assertIn("image_not_found", [item["code"] for item in issues])

    def test_no_object_label_cannot_have_boxes(self):
        issues = self.validate(images=[image_row(image_label="no_object")])
        self.assertIn("no_object_has_boxes", [item["code"] for item in issues])

    def test_image_with_class_but_no_box_gets_warning(self):
        issues = self.validate(objects=[])
        self.assertIn("missing_object_annotations", [item["code"] for item in issues])
        self.assertTrue(all(item["severity"] != "error" for item in issues))

    def test_unsafe_relative_path_is_rejected(self):
        issues = self.validate(images=[image_row(file_name="../outside.png")], objects=[])
        self.assertIn("unsafe_image_path", [item["code"] for item in issues])

    def test_reviewed_yes_requires_annotator(self):
        issues = self.validate(images=[image_row(annotator="")])
        self.assertIn("missing_annotator", [item["code"] for item in issues])


if __name__ == "__main__":
    unittest.main()
