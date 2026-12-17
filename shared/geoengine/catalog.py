"""Nordl map catalog helpers (nordl.catalog.v0)."""
from __future__ import annotations

import json
from pathlib import Path


def load_catalog(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != "nordl.catalog.v0":
        raise ValueError("schema must be nordl.catalog.v0")
    if not isinstance(data.get("datasets"), list):
        raise ValueError("datasets list required")
    return data


def dataset_summaries(catalog):
    out = []
    for ds in catalog.get("datasets", []):
        out.append({
            "id": ds.get("id"),
            "title": ds.get("title"),
            "modules": ds.get("modules") or ds.get("domains") or [],
            "views_preferred": ds.get("views_preferred") or [],
            "source": ds.get("source"),
            "license": ds.get("license"),
            "path": ds.get("path"),
        })
    return out


def resolve_dataset(catalog, dataset_id, base_dir):
    base = Path(base_dir)
    for ds in catalog.get("datasets", []):
        if ds.get("id") == dataset_id:
            rel = ds.get("path")
            if not rel:
                raise ValueError("dataset path missing")
            path = (base / rel).resolve()
            if not str(path).startswith(str(base.resolve())):
                raise ValueError("dataset path escapes base directory")
            if not path.is_file():
                raise FileNotFoundError(str(path))
            return json.loads(path.read_text(encoding="utf-8"))
    raise KeyError(dataset_id)
