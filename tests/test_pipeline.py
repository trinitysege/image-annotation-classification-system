import tempfile
import unittest
from pathlib import Path

from image_annotator.config import load_config
from image_annotator.pipeline import run_validation


class PipelineTests(unittest.TestCase):
    def test_sample_pipeline_writes_reports(self):
        root = Path(__file__).parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            summary = run_validation(
                root / "data" / "annotations" / "image_labels.csv",
                root / "data" / "annotations" / "object_annotations.csv",
                root / "data" / "images",
                tmp,
                load_config(root / "config" / "labels.json"),
            )
            output = Path(tmp)
            self.assertEqual(7, summary["total_images"])
            self.assertEqual(7, summary["total_object_annotations"])
            self.assertTrue(summary["validation_passed"])
            self.assertTrue((output / "summary.md").is_file())
            self.assertTrue((output / "summary.json").is_file())
            self.assertTrue((output / "validation_issues.csv").is_file())


if __name__ == "__main__":
    unittest.main()
