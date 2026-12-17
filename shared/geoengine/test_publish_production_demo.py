import json
import tempfile
import unittest
from pathlib import Path

from catalog import load_catalog, resolve_dataset
from merge_catalog import merge
from publish_production_demo import run


class TestPublishProductionDemo(unittest.TestCase):
    def test_publish(self):
        with tempfile.TemporaryDirectory() as d:
            summary = run(d)
            self.assertEqual(
                set(summary["datasets"]),
                {
                    "energy-sites-snapshot-v0",
                    "intelligence-snapshot-v0",
                    "maritime-investigation-snapshot-v0",
                },
            )
            cat = load_catalog(Path(d) / "catalog.json")
            energy = resolve_dataset(cat, "energy-sites-snapshot-v0", d)
            intel = resolve_dataset(cat, "intelligence-snapshot-v0", d)
            mar = resolve_dataset(cat, "maritime-investigation-snapshot-v0", d)
            self.assertEqual(energy["schema"], "nordl.layer.v0")
            self.assertEqual(intel["schema"], "nordl.layer.v0")
            self.assertEqual(mar["schema"], "nordl.layer.v0")
            self.assertIn("placement", mar)

    def test_merge_external(self):
        with tempfile.TemporaryDirectory() as d:
            run(d)
            extra = Path(d) / "extra.json"
            extra.write_text(
                json.dumps({
                    "schema": "nordl.layer.v0",
                    "id": "external-test-v0",
                    "title": "External",
                    "source": "test",
                    "license": "original",
                    "layers": [],
                }),
                encoding="utf-8",
            )
            result = merge(d, [str(extra)])
            self.assertIn("external-test-v0", result["datasets"])
            cat = load_catalog(Path(d) / "catalog.json")
            doc = resolve_dataset(cat, "external-test-v0", d)
            self.assertEqual(doc["id"], "external-test-v0")


if __name__ == "__main__":
    unittest.main()
