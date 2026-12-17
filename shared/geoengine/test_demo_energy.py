"""Tests for energy demo export and layer validation."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from demo_energy import run
from validate_layer import validate_document, validate_file


class TestDemoEnergy(unittest.TestCase):
    def test_run_and_validate(self):
        with TemporaryDirectory() as d:
            summary = run(d)
            self.assertEqual(summary["nodes"], 4)
            self.assertEqual(summary["edges"], 3)
            self.assertAlmostEqual(summary["flows"]["e1"], 30.0)
            path = Path(d) / "layer.json"
            self.assertTrue(path.is_file())
            errs = validate_file(path)
            self.assertEqual(errs, [])
            doc = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(doc["schema"], "nordl.layer.v0")
            types = {layer["type"] for layer in doc["layers"]}
            self.assertEqual(types, {"line", "point", "network"})


class TestValidateLayer(unittest.TestCase):
    def test_rejects_bad_schema(self):
        errs = validate_document({"schema": "nope", "id": "x", "source": "s", "license": "l", "domain": {"kind": "local_metric", "unit": "m"}, "layers": []})
        self.assertTrue(any("schema" in e for e in errs))

    def test_accepts_minimal(self):
        doc = {
            "schema": "nordl.layer.v0",
            "id": "x",
            "source": "s",
            "license": "l",
            "domain": {"kind": "local_metric", "unit": "m"},
            "layers": [],
        }
        self.assertEqual(validate_document(doc), [])


if __name__ == "__main__":
    unittest.main()
