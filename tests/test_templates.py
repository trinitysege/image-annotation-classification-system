import tempfile
import unittest
from pathlib import Path

from PIL import Image

from image_annotator.templates import create_templates


class TemplateTests(unittest.TestCase):
    def test_creates_two_templates_and_reads_image_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            images = root / "images"
            output = root / "annotations"
            images.mkdir()
            Image.new("RGB", (80, 60), "white").save(images / "sample.png")
            image_csv, object_csv = create_templates(images, output)
            content = image_csv.read_text(encoding="utf-8")
            self.assertIn("sample.png,80,60", content)
            self.assertTrue(object_csv.exists())

    def test_refuses_to_overwrite_without_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            images = root / "images"
            output = root / "annotations"
            images.mkdir()
            Image.new("RGB", (20, 10), "white").save(images / "a.png")
            create_templates(images, output)
            with self.assertRaises(FileExistsError):
                create_templates(images, output)

    def test_empty_image_folder_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            images = root / "images"
            images.mkdir()
            with self.assertRaisesRegex(ValueError, "No supported image"):
                create_templates(images, root / "annotations")


if __name__ == "__main__":
    unittest.main()
