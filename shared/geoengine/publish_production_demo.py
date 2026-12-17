"""Publish sample Energy + Intelligence + Maritime datasets into one catalog.

Thin production publish path:
  domain builders → nordl.layer.v0 files → nordl.catalog.v0

Usage:
    python shared/geoengine/publish_production_demo.py /tmp/nordl-prod-catalog
    python shared/geoengine/serve_catalog.py /tmp/nordl-prod-catalog --port 8765

Optional: merge MH370 registry export after publish:
    python shared/geoengine/merge_catalog.py /tmp/nordl-prod-catalog \
        --layer /tmp/mh370-registry-map/layer.json

Not live production data — fixture-quality snapshots with production schema.
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from demo_energy import run as run_energy
from intelligence_export import export_intelligence_layer
from merge_catalog import merge as merge_layers


def _write_intelligence(out_dir: Path):
    issuers = [
        {"id": "NO-ex", "label": "Oslo exchange (demo)", "sector": "markets", "x": 0.0, "y": 0.0},
        {"id": "FI-pwr", "label": "Finland power desk (demo)", "sector": "energy", "x": 40.0, "y": 10.0},
        {"id": "SE-ind", "label": "Nordic industrial (demo)", "sector": "industrials", "x": 20.0, "y": -30.0},
    ]
    relationships = [
        {"from": "NO-ex", "to": "FI-pwr", "kind": "data_feed", "evidence": "synthetic"},
        {"from": "NO-ex", "to": "SE-ind", "kind": "listing", "evidence": "synthetic"},
    ]
    doc = export_intelligence_layer(
        issuers,
        relationships,
        doc_id="intelligence-snapshot-v0",
        title="Intelligence relationship snapshot (demo)",
        source="synthetic production-path demo",
        license="original",
    )
    doc["placement"] = {
        "lon_deg": 10.75,
        "lat_deg": 59.91,
        "heading_deg": 0.0,
        "source": "synthetic",
        "license": "original",
        "method": "equirectangular_small_site",
        "note": "Demo anchor (Oslo area) — not live exchange coordinates",
    }
    doc["domain"]["placement"] = doc["placement"]
    doc["views_preferred"] = ["planar2d", "globe"]
    path = out_dir / "intelligence-layer.json"
    path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return {
        "id": doc["id"],
        "title": doc["title"],
        "path": path.name,
        "modules": doc.get("modules") or ["intelligence", "markets"],
        "views_preferred": doc.get("views_preferred") or [],
        "source": doc["source"],
        "license": doc["license"],
        "has_placement": True,
    }


def _write_energy(out_dir: Path):
    tmp = out_dir / "_energy_build"
    if tmp.exists():
        shutil.rmtree(tmp)
    run_energy(str(tmp))
    src = tmp / "layer.json"
    dest = out_dir / "energy-layer.json"
    doc = json.loads(src.read_text(encoding="utf-8"))
    doc["id"] = "energy-sites-snapshot-v0"
    doc["title"] = "Energy feeder snapshot (demo)"
    doc["modules"] = ["energy"]
    doc["views_preferred"] = ["planar2d", "scene3d"]
    doc["placement"] = {
        "lon_deg": 24.94,
        "lat_deg": 60.17,
        "heading_deg": 0.0,
        "source": "synthetic",
        "license": "original",
        "method": "equirectangular_small_site",
        "note": "Demo anchor (Helsinki area) — not a real substation",
    }
    doc["domain"]["placement"] = doc["placement"]
    dest.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    shutil.rmtree(tmp)
    return {
        "id": doc["id"],
        "title": doc["title"],
        "path": dest.name,
        "modules": doc["modules"],
        "views_preferred": doc["views_preferred"],
        "source": doc["source"],
        "license": doc["license"],
        "has_placement": True,
    }


def _write_maritime_investigation(out_dir: Path):
    """Lightweight residual-attention snapshot (method demo; not MH370 location)."""
    cells = []
    for j in range(3):
        for i in range(3):
            x, y = (i - 1) * 20.0, (j - 1) * 20.0
            residual = 0.05 if (i, j) == (1, 1) else 0.12
            cells.append({
                "id": f"cell-{i}-{j}",
                "geometry": {
                    "type": "polygon",
                    "coordinates": [
                        [x - 8, y - 8], [x + 8, y - 8], [x + 8, y + 8], [x - 8, y + 8], [x - 8, y - 8],
                    ],
                },
                "properties": {
                    "residual": residual,
                    "note": "Synthetic residual cell — not a wreck site",
                },
                "source": "synthetic production-path demo",
                "license": "original",
            })
    attention = [
        {
            "id": "att-1",
            "geometry": {"type": "point", "coordinates": [-20.0, 20.0]},
            "properties": {"label": "Attention rank 1", "meaning": "further data, not a location claim"},
            "source": "synthetic production-path demo",
            "license": "original",
        },
        {
            "id": "att-2",
            "geometry": {"type": "point", "coordinates": [20.0, -20.0]},
            "properties": {"label": "Attention rank 2", "meaning": "further data, not a location claim"},
            "source": "synthetic production-path demo",
            "license": "original",
        },
    ]
    placement = {
        "lon_deg": 90.0,
        "lat_deg": -30.0,
        "heading_deg": 0.0,
        "source": "synthetic",
        "license": "original",
        "method": "equirectangular_small_site",
        "note": "Demo ocean anchor only",
    }
    doc = {
        "schema": "nordl.layer.v0",
        "id": "maritime-investigation-snapshot-v0",
        "title": "Maritime investigation residual snapshot (demo)",
        "domain": {
            "kind": "local_metric",
            "unit": "m",
            "axis": "x_east_y_north",
            "crs": None,
            "origin_note": "Synthetic investigation grid",
            "placement": placement,
        },
        "placement": placement,
        "source": "synthetic production-path demo",
        "license": "original",
        "modules": ["maritime", "investigation"],
        "views_preferred": ["planar2d", "globe"],
        "disclaimer": "Synthetic method demo. No aircraft location claimed.",
        "layers": [
            {
                "id": "residual-cells",
                "title": "Residual cells",
                "type": "polygon",
                "source": "synthetic production-path demo",
                "license": "original",
                "style_hint": {"color": "#e67e22"},
                "features": cells,
            },
            {
                "id": "attention",
                "title": "Attention ranks",
                "type": "point",
                "source": "synthetic production-path demo",
                "license": "original",
                "style_hint": {"color": "#f1c40f"},
                "features": attention,
            },
        ],
    }
    path = out_dir / "maritime-layer.json"
    path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return {
        "id": doc["id"],
        "title": doc["title"],
        "path": path.name,
        "modules": doc["modules"],
        "views_preferred": doc["views_preferred"],
        "source": doc["source"],
        "license": doc["license"],
        "has_placement": True,
    }


def run(destination: str, extra_layers=None):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    datasets = [
        _write_energy(out),
        _write_intelligence(out),
        _write_maritime_investigation(out),
    ]
    catalog = {
        "schema": "nordl.catalog.v0",
        "title": "Nordl production-path demo catalog",
        "source": "publish_production_demo.py",
        "license": "original",
        "disclaimer": "Synthetic snapshots with production schema — not live market data",
        "datasets": datasets,
    }
    (out / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")

    imported = []
    if extra_layers:
        result = merge_layers(str(out), list(extra_layers))
        imported = result.get("imported") or []

    summary = {
        "root": str(out),
        "datasets": [
            d["id"]
            for d in json.loads((out / "catalog.json").read_text(encoding="utf-8")).get("datasets", [])
        ],
        "imported": imported,
        "serve": f"python shared/geoengine/serve_catalog.py {out} --port 8765",
        "widget": "shared/viewer/map_widget.html",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("destination", nargs="?", default="/tmp/nordl-prod-catalog")
    p.add_argument(
        "--import-layer",
        action="append",
        default=[],
        help="Extra nordl.layer.v0 JSON to merge (e.g. MH370 registry export)",
    )
    args = p.parse_args()
    print(json.dumps(run(args.destination, extra_layers=args.import_layer or None), indent=2))


if __name__ == "__main__":
    main()
