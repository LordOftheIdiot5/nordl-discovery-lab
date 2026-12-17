"""Tiny combined demo: GridVectorField + particle advection + layer/GeoJSON export.

Pure standard library. Embeds a minimal RK2 advect (same contract as MH370)
so discovery-lab stays self-contained for CI and demos.

Usage (from repo root):
    python shared/geoengine/demo_drift.py /tmp/nordl-drift-demo

Writes:
    particles.geojson   — LineString tracks for a simple viewer
    layer.json          — nordl.layer.v0 document
    summary.json        — endpoints and field metadata
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from fields import GridVectorField


def advect(field, x, y, duration, step):
    if not callable(field):
        raise TypeError("field must be callable")
    if not all(map(math.isfinite, (x, y, duration, step))) or duration < 0 or step <= 0:
        raise ValueError("invalid integration parameters")
    t = 0.0
    while t < duration:
        h = min(step, duration - t)
        u, v = field(t, x, y)
        a, b = field(t + h / 2, x + h * u / 2, y + h * v / 2)
        x, y = x + h * a, y + h * b
        if not all(map(math.isfinite, (x, y))):
            raise ValueError("nonfinite position")
        t += h
    return x, y


def track(field, x0, y0, duration, step, record_every):
    """Return list of (t, x, y) along the path."""
    points = [(0.0, x0, y0)]
    t = 0.0
    x, y = x0, y0
    next_record = record_every
    while t < duration:
        h = min(step, duration - t, next_record - t if next_record <= duration else step)
        if h <= 0:
            h = min(step, duration - t)
        u, v = field(t, x, y)
        a, b = field(t + h / 2, x + h * u / 2, y + h * v / 2)
        x, y = x + h * a, y + h * b
        t += h
        if t >= next_record - 1e-12 or abs(t - duration) < 1e-12:
            points.append((t, x, y))
            next_record += record_every
    return points


def build_field():
    # Mild shear: u increases with y, small northward v
    # 4x4 cell centres over a 40 m domain (spacing 10 m)
    u = (
        (0.5, 0.5, 0.5, 0.5),
        (0.8, 0.9, 1.0, 1.0),
        (1.1, 1.2, 1.3, 1.3),
        (1.4, 1.5, 1.6, 1.6),
    )
    v = (
        (0.05, 0.05, 0.04, 0.04),
        (0.06, 0.06, 0.05, 0.05),
        (0.07, 0.07, 0.06, 0.06),
        (0.08, 0.08, 0.07, 0.07),
    )
    return GridVectorField(
        u_grid=u,
        v_grid=v,
        spacing_m=10.0,
        origin_xy=(0.0, 0.0),
        sample_mode="cell_centre",
        interpolation="bilinear",
        source="synthetic demo",
        license="original",
    )


def run(destination: str):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    field = build_field()

    seeds = [(8.0, 8.0), (12.0, 12.0), (18.0, 10.0)]
    duration = 15.0
    step = 0.5
    tracks = []
    for i, (x0, y0) in enumerate(seeds):
        pts = track(field, x0, y0, duration, step, record_every=2.5)
        tracks.append({"id": f"p{i}", "start": [x0, y0], "points": pts})

    # GeoJSON (local metres as plain coordinates — viewer must treat as cartesian)
    features = []
    for tr in tracks:
        coords = [[x, y] for _, x, y in tr["points"]]
        features.append({
            "type": "Feature",
            "properties": {
                "id": tr["id"],
                "note": "Synthetic drift; local metres; no real-world claim",
            },
            "geometry": {"type": "LineString", "coordinates": coords},
        })
        features.append({
            "type": "Feature",
            "properties": {"id": tr["id"] + "-end", "role": "endpoint"},
            "geometry": {
                "type": "Point",
                "coordinates": coords[-1],
            },
        })
    geojson = {
        "type": "FeatureCollection",
        "properties": {
            "crs_note": "local metric metres, not WGS84",
            "source": "synthetic demo",
            "license": "original",
        },
        "features": features,
    }
    (out / "particles.geojson").write_text(json.dumps(geojson, indent=2), encoding="utf-8")

    # nordl.layer.v0 document
    particle_items = []
    for tr in tracks:
        for t, x, y in tr["points"]:
            particle_items.append({
                "id": tr["id"],
                "coordinates": [round(x, 6), round(y, 6)],
                "t": round(t, 6),
            })
    layer_doc = {
        "schema": "nordl.layer.v0",
        "id": "demo-drift-v0",
        "title": "Synthetic current drift demo",
        "domain": {
            "kind": "local_metric",
            "unit": "m",
            "axis": "x_east_y_north",
            "crs": None,
            "origin_note": "40 m synthetic domain; cell centres at 5,15,25,35",
        },
        "source": "synthetic demo",
        "license": "original",
        "layers": [
            {
                "id": "tracks",
                "title": "Particle tracks",
                "type": "particles",
                "source": "synthetic demo",
                "license": "original",
                "style_hint": {"color": "#3498db"},
                "features": [{
                    "id": "ensemble",
                    "geometry": {"type": "particles", "items": particle_items},
                    "properties": {
                        "field": "synthetic-shear-v0",
                        "duration_s": duration,
                        "note": "Synthetic validation only",
                    },
                    "source": "synthetic demo",
                    "license": "original",
                }],
            }
        ],
    }
    (out / "layer.json").write_text(json.dumps(layer_doc, indent=2), encoding="utf-8")

    summary = {
        "field": {
            "shape": list(field.shape),
            "spacing_m": field.spacing_m,
            "interpolation": field.interpolation,
            "source": field.source,
        },
        "duration_s": duration,
        "seeds": seeds,
        "endpoints": [
            {"id": tr["id"], "xy": [tr["points"][-1][1], tr["points"][-1][2]]}
            for tr in tracks
        ],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    import sys
    dest = sys.argv[1] if len(sys.argv) > 1 else "/tmp/nordl-drift-demo"
    result = run(dest)
    print(json.dumps(result, indent=2))
