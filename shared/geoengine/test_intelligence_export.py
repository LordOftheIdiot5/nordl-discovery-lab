"""Tests for intelligence_export."""
import unittest
from intelligence_export import export_intelligence_layer
from validate_layer import validate_document


class TestIntelligenceExport(unittest.TestCase):
    def test_export_valid(self):
        doc = export_intelligence_layer(
            [
                {"id": "a", "label": "A", "sector": "energy"},
                {"id": "b", "label": "B"},
            ],
            [{"from": "a", "to": "b", "kind": "contract", "evidence": "synthetic"}],
            source="fixture",
            license="original",
        )
        self.assertEqual(validate_document(doc), [])
        self.assertEqual(len(doc["layers"]), 2)
        self.assertEqual(len(doc["layers"][0]["features"]), 2)
        self.assertEqual(len(doc["layers"][1]["features"]), 1)

    def test_unknown_edge(self):
        with self.assertRaises(ValueError):
            export_intelligence_layer(
                [{"id": "a"}],
                [{"from": "a", "to": "missing"}],
                source="f",
                license="o",
            )


if __name__ == "__main__":
    unittest.main()
