"""Placement anchors: map local metric coordinates onto a geographic pose.

Research helper only. Uses a simple equirectangular approximation suitable for
small sites (hundreds of metres to a few km). Not a full geodetic engine.

Anchor fields (on a layer document or domain):
    lon_deg, lat_deg   — geographic origin of local (0, 0)
    heading_deg        — clockwise from true north for +y (local north) axis
    source, license    — provenance of the chosen anchor

Without an anchor, local_metric layers stay in planar2d / local scene3d only.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, isfinite, radians, sin

# Mean Earth radius (m) — spherical approximation
EARTH_RADIUS_M = 6371000.0


@dataclass(frozen=True)
class PlacementAnchor:
    lon_deg: float
    lat_deg: float
    heading_deg: float = 0.0  # +y local axis relative to true north, clockwise
    source: str = "synthetic"
    license: str = "original"

    def __post_init__(self):
        if not all(map(isfinite, (self.lon_deg, self.lat_deg, self.heading_deg))):
            raise ValueError("nonfinite anchor")
        if not (-180.0 <= self.lon_deg <= 180.0):
            raise ValueError("lon out of range")
        if not (-90.0 <= self.lat_deg <= 90.0):
            raise ValueError("lat out of range")
        if not self.source.strip() or not self.license.strip():
            raise ValueError("missing provenance")

    def to_dict(self):
        return {
            "lon_deg": self.lon_deg,
            "lat_deg": self.lat_deg,
            "heading_deg": self.heading_deg,
            "source": self.source,
            "license": self.license,
            "method": "equirectangular_small_site",
        }


def local_to_lonlat(anchor: PlacementAnchor, x_m: float, y_m: float):
    """Convert local east-north metres to approximate lon/lat degrees.

    Local axes after heading: x east, y north in the site frame, then rotated
    by heading_deg clockwise from true north for the +y axis.
    """
    if not (isfinite(x_m) and isfinite(y_m)):
        raise ValueError("nonfinite local coordinates")
    # Rotate local (x east, y north) by heading (clockwise from north for +y).
    # Equivalent: angle of +x from east = heading.
    h = radians(anchor.heading_deg)
    east = x_m * cos(h) + y_m * sin(h)
    north = -x_m * sin(h) + y_m * cos(h)
    lat0 = radians(anchor.lat_deg)
    dlat = north / EARTH_RADIUS_M
    dlon = east / (EARTH_RADIUS_M * max(1e-12, cos(lat0)))
    return anchor.lon_deg + dlon * 180.0 / 3.141592653589793, anchor.lat_deg + dlat * 180.0 / 3.141592653589793


def lonlat_to_local(anchor: PlacementAnchor, lon_deg: float, lat_deg: float):
    """Inverse of local_to_lonlat (same small-site approximation)."""
    if not all(map(isfinite, (lon_deg, lat_deg))):
        raise ValueError("nonfinite lon/lat")
    lat0 = radians(anchor.lat_deg)
    dlat = radians(lat_deg - anchor.lat_deg)
    dlon = radians(lon_deg - anchor.lon_deg)
    north = dlat * EARTH_RADIUS_M
    east = dlon * EARTH_RADIUS_M * cos(lat0)
    h = radians(anchor.heading_deg)
    # Inverse rotation
    x = east * cos(h) - north * sin(h)
    y = east * sin(h) + north * cos(h)
    return x, y


def project_feature_points(anchor: PlacementAnchor, coordinates):
    """Map a list of [x,y] or [x,y,z] local points to [[lon,lat], ...]."""
    out = []
    for pt in coordinates:
        if len(pt) < 2:
            raise ValueError("coordinate needs x,y")
        lon, lat = local_to_lonlat(anchor, float(pt[0]), float(pt[1]))
        out.append([lon, lat])
    return out


def anchor_from_dict(data):
    if not isinstance(data, dict):
        raise ValueError("anchor must be an object")
    return PlacementAnchor(
        lon_deg=float(data["lon_deg"]),
        lat_deg=float(data["lat_deg"]),
        heading_deg=float(data.get("heading_deg", 0.0)),
        source=str(data.get("source", "synthetic")),
        license=str(data.get("license", "original")),
    )
