"""Smoke test for the combined drift demo."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from demo_drift import run


class TestDemoDrift(unittest.TestCase):
    def test_outputs(self):
        with TemporaryDirectory() as d:
            summary = run(d)
            root = Path(d)
            self.assertTrue((root / "particles.geojson").is_file())
            self.assertTrue((root / "layer.json").is_file())
            self.assertTrue((root / "summary.json").is_file())
            geo = json.loads((root / "particles.geojson").read_text(encoding="utf-8"))
            self.assertEqual(geo["type"], "FeatureCollection")
            self.assertGreaterEqual(len(geo["features"]), 3)
            layer = json.loads((root / "layer.json").read_text(encoding="utf-8"))
            self.assertEqual(layer["schema"], "nordl.layer.v0")
            self.assertEqual(layer["layers"][0]["type"], "particles")
            self.assertEqual(len(summary["endpoints"]), 3)
            for ep in summary["endpoints"]:
                self.assertEqual(len(ep["xy"]), 2)


if __name__ == "__main__":
    unittest.main()
