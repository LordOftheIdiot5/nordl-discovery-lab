"""Publish a nordl.layer.v0 (or minimal sites/issuers snapshot) into a catalog.

Does not touch Nordl One, Live, Intelligence, Energy, or Stockwatch code.
Anything that can write a JSON file can feed the map stack:

    python shared/geoengine/publish_from_snapshot.py /tmp/nordl-prod-catalog \\
        path/to/my-layer.json

    # or minimal site list (converted for you):
    python shared/geoengine/publish_from_snapshot.py /tmp/nordl-prod-catalog \\
        path/to/sites.json --as sites

Then serve as usual:

    python shared/geoengine/serve_catalog.py /tmp/nordl-prod-catalog --port 8765

"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from merge_catalog import merge


def sites_to_layer(data: dict) -> dict:
    """Minimal energy-style snapshot.

    {
      "id": "my-sites-v0",
      "title": "…",
      "modules": ["energy"],
      "sites": [{"id", "label", "x", "y", "kind"?}]
      optional "lines": [{"id", "from", "to"}] with site ids
      optional placement: {lat_deg, lon_deg, heading_deg?}
    }
    """
    sites = data.get("sites") or []
    if not sites:
        raise ValueError("sites list required")
    by_id = {}
    points = []
    for s in sites:
        sid = str(s["id"])
        if sid in by_id:
            raise ValueError(f"duplicate site id {sid}")
        x, y = float(s["x"]), float(s["y"])
        by_id[sid] = (x, y)
        points.append({
            "id": sid,
            "geometry": {"type": "point", "coordinates": [x, y]},
            "properties": {
                "label": s.get("label", sid),
                "kind": s.get("kind", "site"),
                **{k: v for k, v in s.items() if k not in ("id", "label", "x", "y", "kind")},
            },
            "source": data.get("source", "snapshot"),
            "license": data.get("license", "unknown"),
        })

    lines = []
    for i, ln in enumerate(data.get("lines") or []):
        a, b = str(ln["from"]), str(ln["to"])
        if a not in by_id or b not in by_id:
            raise ValueError(f"line references unknown site: {a}->{b}")
        lines.append({
            "id": str(ln.get("id", f"line-{i}")),
            "geometry": {"type": "line", "coordinates": [list(by_id[a]), list(by_id[b])]},
            "properties": {"kind": ln.get("kind", "link")},
            "source": data.get("source", "snapshot"),
            "license": data.get("license", "unknown"),
        })

    doc_id = data.get("id") or "sites-snapshot-v0"
    placement = data.get("placement")
    doc = {
        "schema": "nordl.layer.v0",
        "id": doc_id,
        "title": data.get("title") or doc_id,
        "domain": {
            "kind": "local_metric",
            "unit": data.get("unit", "m"),
            "axis": "x_east_y_north",
            "crs": None,
            "origin_note": data.get("origin_note", "snapshot publish_from_snapshot"),
        },
        "source": data.get("source", "snapshot"),
        "license": data.get("license", "unknown"),
        "modules": data.get("modules") or ["energy"],
        "views_preferred": data.get("views_preferred") or ["planar2d"],
        "layers": [],
    }
    if placement:
        doc["placement"] = placement
        doc["domain"]["placement"] = placement
        doc["views_preferred"] = data.get("views_preferred") or ["planar2d", "globe"]
    if lines:
        doc["layers"].append({
            "id": "links",
            "title": "Links",
            "type": "line",
            "source": doc["source"],
            "license": doc["license"],
            "style_hint": {"color": "#e67e22", "width": 2},
            "features": lines,
        })
    doc["layers"].append({
        "id": "sites",
        "title": "Sites",
        "type": "point",
        "source": doc["source"],
        "license": doc["license"],
        "style_hint": {"color": "#2980b9"},
        "features": points,
    })
    return doc


def issuers_to_layer(data: dict) -> dict:
    """Minimal intelligence-style snapshot → full layer via intelligence_export."""
    from intelligence_export import export_intelligence_layer

    issuers = data.get("issuers") or []
    relationships = data.get("relationships") or []
    doc = export_intelligence_layer(
        issuers,
        relationships,
        doc_id=data.get("id") or "issuers-snapshot-v0",
        title=data.get("title") or "Issuers snapshot",
        source=data.get("source", "snapshot"),
        license=data.get("license", "unknown"),
    )
    if data.get("modules"):
        doc["modules"] = data["modules"]
    if data.get("placement"):
        doc["placement"] = data["placement"]
        doc["domain"]["placement"] = data["placement"]
        doc["views_preferred"] = data.get("views_preferred") or ["planar2d", "globe"]
    return doc


def load_as_layer(path: Path, mode: str) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if mode == "layer" or data.get("schema") == "nordl.layer.v0":
        if data.get("schema") != "nordl.layer.v0":
            raise ValueError("expected schema nordl.layer.v0 (or use --as sites|issuers)")
        return data
    if mode == "sites":
        return sites_to_layer(data)
    if mode == "issuers":
        return issuers_to_layer(data)
    raise ValueError(f"unknown mode {mode}")


def publish(catalog_dir: str, snapshot_path: str, mode: str = "auto"):
    path = Path(snapshot_path)
    if mode == "auto":
        raw = json.loads(path.read_text(encoding="utf-8"))
        if raw.get("schema") == "nordl.layer.v0":
            mode = "layer"
        elif "sites" in raw:
            mode = "sites"
        elif "issuers" in raw:
            mode = "issuers"
        else:
            raise ValueError("cannot detect format; pass --as layer|sites|issuers")
    doc = load_as_layer(path, mode if mode != "auto" else mode)
    # write temp then merge
    out = Path(catalog_dir)
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / f"_incoming-{doc['id']}.json"
    tmp.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    result = merge(str(out), [str(tmp)])
    tmp.unlink(missing_ok=True)
    return {"published": doc["id"], **result}


def main():
    p = argparse.ArgumentParser(description="Drop a snapshot into the map catalog (no other systems)")
    p.add_argument("catalog_dir", help="Catalog directory (created if missing)")
    p.add_argument("snapshot", help="JSON file: full layer, or sites/issuers snapshot")
    p.add_argument("--as", dest="mode", choices=("auto", "layer", "sites", "issuers"), default="auto")
    args = p.parse_args()
    print(json.dumps(publish(args.catalog_dir, args.snapshot, mode=args.mode), indent=2))


if __name__ == "__main__":
    main()
