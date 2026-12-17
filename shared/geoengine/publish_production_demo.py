"""Publish sample Energy + Intelligence datasets into one catalog directory.

This is the thin "production publish path" prototype:
  domain builders → nordl.layer.v0 files → nordl.catalog.v0

Usage:
    python shared/geoengine/publish_production_demo.py /tmp/nordl-prod-catalog
    python shared/geoengine/serve_catalog.py /tmp/nordl-prod-catalog --port 8765

Then open shared/viewer/map_widget.html (catalog_base http://127.0.0.1:8765).

Not live Nordl Energy / Stockwatch production data — fixture-quality snapshots
with the same schema production should emit.
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from demo_energy import run as run_energy
from intelligence_export import export_intelligence_layer


def _write_intelligence(out_dir: Path):
    """Synthetic intelligence snapshot with explicit lon/lat for globe path."""
    # Local metric with placement so globe widget can show something geographic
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


def run(destination: str):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    energy_ds = _write_energy(out)
    intel_ds = _write_intelligence(out)
    catalog = {
        "schema": "nordl.catalog.v0",
        "title": "Nordl production-path demo catalog",
        "source": "publish_production_demo.py",
        "license": "original",
        "disclaimer": "Synthetic snapshots with production schema — not live market data",
        "datasets": [energy_ds, intel_ds],
    }
    (out / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    summary = {
        "root": str(out),
        "datasets": [d["id"] for d in catalog["datasets"]],
        "serve": f"python shared/geoengine/serve_catalog.py {out} --port 8765",
        "widget": "shared/viewer/map_widget.html",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("destination", nargs="?", default="/tmp/nordl-prod-catalog")
    args = p.parse_args()
    print(json.dumps(run(args.destination), indent=2))


if __name__ == "__main__":
    main()
