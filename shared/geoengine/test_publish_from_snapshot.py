import json
import tempfile
import unittest
from pathlib import Path

from catalog import load_catalog, resolve_dataset
from publish_from_snapshot import publish, sites_to_layer


class TestPublishFromSnapshot(unittest.TestCase):
    def test_sites_to_layer(self):
        doc = sites_to_layer({
            "id": "t1",
            "sites": [{"id": "a", "x": 0, "y": 0}, {"id": "b", "x": 1, "y": 2}],
            "lines": [{"from": "a", "to": "b"}],
        })
        self.assertEqual(doc["schema"], "nordl.layer.v0")
        self.assertEqual(len(doc["layers"]), 2)

    def test_publish_fixture(self):
        root = Path(__file__).resolve().parents[1]
        fixture = root / "fixtures" / "example-sites-snapshot.json"
        if not fixture.is_file():
            self.skipTest("fixture missing")
        with tempfile.TemporaryDirectory() as d:
            result = publish(d, str(fixture), mode="sites")
            self.assertEqual(result["published"], "example-live-sites-v0")
            cat = load_catalog(Path(d) / "catalog.json")
            doc = resolve_dataset(cat, "example-live-sites-v0", d)
            self.assertEqual(doc["schema"], "nordl.layer.v0")
            self.assertIn("placement", doc)


if __name__ == "__main__":
    unittest.main()
