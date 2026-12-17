"""Merge synthetic energy + drift demos into one multi-layer document.

Usage (from repo root):
    python shared/geoengine/demo_combined.py /tmp/nordl-map-demo

Writes:
    layer.json       — combined nordl.layer.v0 (with optional placement)
    catalog.json     — nordl.catalog.v0 entry for this dataset
    summary.json
"""
from __future__ import annotations

import json
from pathlib import Path

from demo_drift import build_field, track
from demo_energy import build_document as build_energy_document, build_feeder
from network import proportional_injection_flows
from placement import PlacementAnchor, local_to_lonlat
from validate_layer import validate_document


def build_drift_layers():
    field = build_field()
    seeds = [(8.0, 8.0), (12.0, 12.0), (18.0, 10.0)]
    duration = 15.0
    step = 0.5
    particle_items = []
    endpoints = []
    for i, (x0, y0) in enumerate(seeds):
        pts = track(field, x0, y0, duration, step, record_every=2.5)
        for t, x, y in pts:
            particle_items.append({
                "id": f"p{i}",
                "coordinates": [round(x, 6), round(y, 6)],
                "t": round(t, 6),
            })
        endpoints.append({"id": f"p{i}", "xy": [pts[-1][1], pts[-1][2]]})
    layers = [{
        "id": "drift-tracks",
        "title": "Particle tracks (synthetic current)",
        "type": "particles",
        "source": "synthetic demo",
        "license": "original",
        "style_hint": {"color": "#3498db"},
        "views_preferred": ["planar2d", "scene3d", "globe"],
        "features": [{
            "id": "ensemble",
            "geometry": {"type": "particles", "items": particle_items},
            "properties": {
                "field": "synthetic-shear-v0",
                "duration_s": duration,
                "note": "Synthetic validation only; no real-world claim",
            },
            "source": "synthetic demo",
            "license": "original",
        }],
    }]
    return layers, {"field": field, "endpoints": endpoints, "duration_s": duration}


def run(destination: str):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)

    network = build_feeder()
    injections = {"src": 30.0, "tx1": 0.0, "load_a": -10.0, "load_b": -20.0}
    flows = proportional_injection_flows(network, injections)
    energy_doc = build_energy_document(network, flows)
    for layer in energy_doc["layers"]:
        layer["views_preferred"] = ["planar2d", "scene3d", "globe"]

    drift_layers, drift_meta = build_drift_layers()

    # Synthetic open-ocean anchor for demo pose only — not a real facility.
    anchor = PlacementAnchor(
        lon_deg=5.0,
        lat_deg=60.0,
        heading_deg=0.0,
        source="synthetic demo",
        license="original",
    )
    sample_lonlat = {
        nid: list(local_to_lonlat(anchor, n.x, n.y))
        for nid, n in network.node_map().items()
    }

    combined = {
        "schema": "nordl.layer.v0",
        "id": "demo-combined-v0",
        "title": "Nordl combined map demo (energy + drift)",
        "domain": {
            "kind": "local_metric",
            "unit": "m",
            "axis": "x_east_y_north",
            "crs": None,
            "origin_note": "Shared synthetic local domain; placement is demo-only",
            "placement": anchor.to_dict(),
        },
        "placement": anchor.to_dict(),
        "source": "synthetic demo",
        "license": "original",
        "views_preferred": ["planar2d", "scene3d", "globe"],
        "modules": ["energy", "maritime"],
        "layers": energy_doc["layers"] + drift_layers,
    }

    errors = validate_document(combined)
    if errors:
        raise ValueError("combined layer invalid: " + "; ".join(errors))

    layer_path = out / "layer.json"
    layer_path.write_text(json.dumps(combined, indent=2), encoding="utf-8")

    catalog = {
        "schema": "nordl.catalog.v0",
        "title": "Nordl map catalog (demo)",
        "source": "synthetic demo",
        "license": "original",
        "datasets": [{
            "id": combined["id"],
            "title": combined["title"],
            "path": "layer.json",
            "modules": combined["modules"],
            "views_preferred": combined["views_preferred"],
            "source": combined["source"],
            "license": combined["license"],
            "has_placement": True,
        }],
    }
    (out / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")

    summary = {
        "layer_count": len(combined["layers"]),
        "layer_ids": [L["id"] for L in combined["layers"]],
        "flows": flows,
        "drift_endpoints": drift_meta["endpoints"],
        "placement": anchor.to_dict(),
        "sample_node_lonlat": sample_lonlat,
        "layer": str(layer_path),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    import sys

    dest = sys.argv[1] if len(sys.argv) > 1 else "/tmp/nordl-map-demo"
    print(json.dumps(run(dest), indent=2))
