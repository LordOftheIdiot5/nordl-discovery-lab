"""Tests for combined map demo and catalog helpers."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from catalog import dataset_summaries, load_catalog, resolve_dataset
from demo_combined import run
from validate_layer import validate_file


class TestCombined(unittest.TestCase):
    def test_combined_catalog_roundtrip(self):
        with TemporaryDirectory() as d:
            summary = run(d)
            self.assertGreaterEqual(summary["layer_count"], 4)
            self.assertIn("drift-tracks", summary["layer_ids"])
            self.assertIn("feeders", summary["layer_ids"])
            self.assertEqual(validate_file(Path(d) / "layer.json"), [])
            catalog = load_catalog(Path(d) / "catalog.json")
            summaries = dataset_summaries(catalog)
            self.assertEqual(len(summaries), 1)
            self.assertEqual(summaries[0]["id"], "demo-combined-v0")
            doc = resolve_dataset(catalog, "demo-combined-v0", d)
            self.assertEqual(doc["schema"], "nordl.layer.v0")
            self.assertEqual(doc["id"], "demo-combined-v0")


if __name__ == "__main__":
    unittest.main()
