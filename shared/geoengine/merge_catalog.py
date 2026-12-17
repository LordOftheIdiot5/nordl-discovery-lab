"""Merge one or more nordl.layer.v0 JSON files into a catalog directory.

Use this to attach MH370 registry exports, combined demos, or live dumps
into the same catalog the map widget and serve_catalog use.

Usage:
    python shared/geoengine/merge_catalog.py /tmp/nordl-prod-catalog \
        --layer /tmp/mh370-registry-map/layer.json \
        --layer /tmp/nordl-map-demo/layer.json

If the destination has no catalog.json, one is created. Existing dataset ids
are replaced when the incoming document id matches.
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def entry_from_doc(doc: dict, filename: str) -> dict:
    if doc.get("schema") != "nordl.layer.v0":
        raise ValueError(f"{filename}: schema must be nordl.layer.v0")
    if not doc.get("id"):
        raise ValueError(f"{filename}: document id required")
    return {
        "id": doc["id"],
        "title": doc.get("title") or doc["id"],
        "path": filename,
        "modules": doc.get("modules") or [],
        "views_preferred": doc.get("views_preferred") or [],
        "source": doc.get("source"),
        "license": doc.get("license"),
        "has_placement": bool(doc.get("placement") or (doc.get("domain") or {}).get("placement")),
    }


def merge(destination: str, layer_paths: list, title=None):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    catalog_path = out / "catalog.json"
    if catalog_path.is_file():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        if catalog.get("schema") != "nordl.catalog.v0":
            raise ValueError("existing catalog.json has wrong schema")
    else:
        catalog = {
            "schema": "nordl.catalog.v0",
            "title": title or "Nordl merged catalog",
            "source": "merge_catalog.py",
            "license": "mixed",
            "datasets": [],
        }

    by_id = {d["id"]: d for d in catalog.get("datasets", []) if d.get("id")}
    imported = []

    for raw in layer_paths:
        src = Path(raw)
        if not src.is_file():
            raise FileNotFoundError(str(src))
        doc = json.loads(src.read_text(encoding="utf-8"))
        safe_name = f"imported-{doc['id'].replace('/', '_')}.json"
        dest_file = out / safe_name
        shutil.copyfile(src, dest_file)
        # Prefer written content with stable name
        dest_file.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        entry = entry_from_doc(doc, safe_name)
        by_id[entry["id"]] = entry
        imported.append(entry["id"])

    catalog["datasets"] = list(by_id.values())
    if title:
        catalog["title"] = title
    catalog_path.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    return {"root": str(out), "imported": imported, "datasets": [d["id"] for d in catalog["datasets"]]}


def main():
    p = argparse.ArgumentParser(description="Merge layer JSON files into a catalog")
    p.add_argument("destination", help="Catalog directory")
    p.add_argument("--layer", action="append", default=[], help="Path to layer.json (repeatable)")
    p.add_argument("--title", default=None)
    args = p.parse_args()
    if not args.layer:
        raise SystemExit("provide at least one --layer")
    print(json.dumps(merge(args.destination, args.layer, title=args.title), indent=2))


if __name__ == "__main__":
    main()
