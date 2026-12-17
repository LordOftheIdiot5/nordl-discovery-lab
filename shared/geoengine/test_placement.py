"""Tests for placement anchors."""
import unittest
from placement import PlacementAnchor, local_to_lonlat, lonlat_to_local


class TestPlacement(unittest.TestCase):
    def setUp(self):
        # Synthetic open-ocean demo anchor — not a real project site
        self.anchor = PlacementAnchor(
            lon_deg=0.0,
            lat_deg=0.0,
            heading_deg=0.0,
            source="synthetic fixture",
            license="original",
        )

    def test_origin(self):
        lon, lat = local_to_lonlat(self.anchor, 0.0, 0.0)
        self.assertAlmostEqual(lon, 0.0, places=9)
        self.assertAlmostEqual(lat, 0.0, places=9)

    def test_east_north(self):
        lon, lat = local_to_lonlat(self.anchor, 100.0, 0.0)
        self.assertGreater(lon, 0.0)
        self.assertAlmostEqual(lat, 0.0, places=6)
        lon2, lat2 = local_to_lonlat(self.anchor, 0.0, 100.0)
        self.assertAlmostEqual(lon2, 0.0, places=6)
        self.assertGreater(lat2, 0.0)

    def test_roundtrip(self):
        for x, y in ((0, 0), (50, -20), (-10, 80)):
            lon, lat = local_to_lonlat(self.anchor, x, y)
            xr, yr = lonlat_to_local(self.anchor, lon, lat)
            self.assertAlmostEqual(xr, x, places=5)
            self.assertAlmostEqual(yr, y, places=5)

    def test_heading_rotate(self):
        a = PlacementAnchor(0.0, 0.0, heading_deg=90.0, source="s", license="o")
        # +y local (north in site frame) points east in world when heading=90
        lon, lat = local_to_lonlat(a, 0.0, 100.0)
        self.assertGreater(lon, 0.0)
        self.assertAlmostEqual(lat, 0.0, places=5)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            PlacementAnchor(200.0, 0.0, source="s", license="o")


if __name__ == "__main__":
    unittest.main()
