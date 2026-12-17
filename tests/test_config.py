import json
import tempfile
import unittest
from pathlib import Path

from image_annotator.config import load_config


class ConfigTests(unittest.TestCase):
    def test_loads_valid_configuration(self):
        path = Path(__file__).parents[1] / "config" / "labels.json"
        config = load_config(path)
        self.assertIn("apple", config["image_labels"])
        self.assertIn("unknown", config["object_labels"])

    def test_missing_file_raises_clear_error(self):
        with self.assertRaises(FileNotFoundError):
            load_config("does-not-exist.json")

    def test_duplicate_labels_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            data = {
                "image_labels": ["apple", "apple"],
                "object_labels": ["apple", "unknown"],
                "unknown_label": "unknown",
            }
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_config(path)


if __name__ == "__main__":
    unittest.main()
