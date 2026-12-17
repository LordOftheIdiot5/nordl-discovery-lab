import json
import tempfile
import unittest
from pathlib import Path

from publish_production_demo import run
from catalog import load_catalog, resolve_dataset


class TestPublishProductionDemo(unittest.TestCase):
    def test_publish(self):
        with tempfile.TemporaryDirectory() as d:
            summary = run(d)
            self.assertEqual(
                set(summary["datasets"]),
                {"energy-sites-snapshot-v0", "intelligence-snapshot-v0"},
            )
            cat = load_catalog(Path(d) / "catalog.json")
            self.assertEqual(cat["schema"], "nordl.catalog.v0")
            energy = resolve_dataset(cat, "energy-sites-snapshot-v0", d)
            intel = resolve_dataset(cat, "intelligence-snapshot-v0", d)
            self.assertEqual(energy["schema"], "nordl.layer.v0")
            self.assertEqual(intel["schema"], "nordl.layer.v0")
            self.assertIn("placement", energy)
            self.assertIn("placement", intel)


if __name__ == "__main__":
    unittest.main()
