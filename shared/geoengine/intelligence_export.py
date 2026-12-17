"""Export a simple intelligence graph to nordl.layer.v0.

This is intentionally generic: Stockwatch (or any module) can pass issuers and
edges without GeoEngine importing Stockwatch code.

Layout: if coordinates are omitted, nodes are placed on a circle in local metric
space for planar visualisation only (not geography).
"""
from __future__ import annotations

import json
import math
from pathlib import Path


def _layout_circle(ids, radius=50.0):
    n = max(1, len(ids))
    coords = {}
    for i, oid in enumerate(ids):
        ang = 2.0 * math.pi * i / n - math.pi / 2
        coords[oid] = [radius * math.cos(ang), radius * math.sin(ang)]
    return coords


def export_intelligence_layer(
    issuers,
    relationships,
    *,
    doc_id="intelligence-export",
    title="Intelligence relationship map",
    source="module export",
    license="original",
):
    """Build a nordl.layer.v0 document.

    issuers: list of dicts with at least "id"; optional label, sector, x, y
    relationships: list of dicts with "from", "to"; optional kind, evidence
    """
    if not issuers:
        raise ValueError("issuers required")
    ids = [str(i["id"]) for i in issuers]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate issuer id")
    layout = _layout_circle(ids)
    for iss in issuers:
        iid = str(iss["id"])
        if "x" in iss and "y" in iss:
            layout[iid] = [float(iss["x"]), float(iss["y"])]

    points = []
    for iss in issuers:
        iid = str(iss["id"])
        props = {
            "label": iss.get("label", iid),
            "kind": "issuer",
        }
        if "sector" in iss:
            props["sector"] = iss["sector"]
        for k, v in iss.items():
            if k in ("id", "label", "sector", "x", "y"):
                continue
            props[k] = v
        points.append({
            "id": iid,
            "geometry": {"type": "point", "coordinates": layout[iid]},
            "properties": props,
            "source": source,
            "license": license,
        })

    lines = []
    known = set(ids)
    for i, rel in enumerate(relationships):
        a, b = str(rel["from"]), str(rel["to"])
        if a not in known or b not in known:
            raise ValueError(f"relationship references unknown issuer: {a}->{b}")
        props = {"kind": rel.get("kind", "related")}
        if "evidence" in rel:
            props["evidence"] = rel["evidence"]
        for k, v in rel.items():
            if k in ("from", "to", "kind", "evidence", "id"):
                continue
            props[k] = v
        lines.append({
            "id": str(rel.get("id", f"rel-{i}")),
            "geometry": {
                "type": "line",
                "coordinates": [layout[a], layout[b]],
            },
            "properties": props,
            "source": source,
            "license": license,
        })

    return {
        "schema": "nordl.layer.v0",
        "id": doc_id,
        "title": title,
        "domain": {
            "kind": "local_metric",
            "unit": "m",
            "axis": "x_east_y_north",
            "crs": None,
            "origin_note": "Abstract layout unless issuer x/y provided",
        },
        "source": source,
        "license": license,
        "modules": ["intelligence", "markets"],
        "views_preferred": ["planar2d"],
        "layers": [
            {
                "id": "issuers",
                "title": "Issuers",
                "type": "point",
                "source": source,
                "license": license,
                "style_hint": {"color": "#9b59b6"},
                "features": points,
            },
            {
                "id": "relationships",
                "title": "Relationships",
                "type": "line",
                "source": source,
                "license": license,
                "style_hint": {"color": "#8e44ad", "width": 2},
                "features": lines,
            },
        ],
    }


def write_intelligence_layer(path, issuers, relationships, **kwargs):
    doc = export_intelligence_layer(issuers, relationships, **kwargs)
    Path(path).write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return doc


if __name__ == "__main__":
    sample = export_intelligence_layer(
        [
            {"id": "a", "label": "Issuer A", "sector": "energy"},
            {"id": "b", "label": "Issuer B", "sector": "industrials"},
            {"id": "c", "label": "Issuer C", "sector": "energy"},
        ],
        [
            {"from": "a", "to": "b", "kind": "contract", "evidence": "synthetic"},
            {"from": "a", "to": "c", "kind": "ownership", "evidence": "synthetic"},
        ],
        source="synthetic demo",
        license="original",
    )
    print(json.dumps(sample, indent=2))
