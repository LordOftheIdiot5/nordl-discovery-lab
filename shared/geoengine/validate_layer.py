"""Structural checks for nordl.layer.v0 documents.

Does not enforce a full JSON Schema; rejects clear contract violations.
Usage:
    python shared/geoengine/validate_layer.py path/to/layer.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ALLOWED_LAYER_TYPES = {
    "point",
    "line",
    "polygon",
    "network",
    "particles",
    "raster_ref",
    "field_ref",
}


def _require(cond, msg, errors):
    if not cond:
        errors.append(msg)


def validate_document(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["document must be an object"]

    _require(doc.get("schema") == "nordl.layer.v0", "schema must be nordl.layer.v0", errors)
    _require(isinstance(doc.get("id"), str) and doc["id"].strip(), "id required", errors)
    _require(isinstance(doc.get("source"), str) and doc["source"].strip(), "source required", errors)
    _require(isinstance(doc.get("license"), str) and doc["license"].strip(), "license required", errors)

    domain = doc.get("domain")
    if not isinstance(domain, dict):
        errors.append("domain object required")
    else:
        _require(domain.get("kind") in ("local_metric", "projected_crs"), "domain.kind invalid", errors)
        _require(domain.get("unit") in ("m", "metre", "meter") or domain.get("kind") == "projected_crs",
                 "domain.unit should be metric for local_metric", errors)

    layers = doc.get("layers")
    if not isinstance(layers, list):
        errors.append("layers must be a list")
        return errors

    for i, layer in enumerate(layers):
        prefix = f"layers[{i}]"
        if not isinstance(layer, dict):
            errors.append(f"{prefix} must be an object")
            continue
        _require(isinstance(layer.get("id"), str) and layer["id"].strip(), f"{prefix}.id required", errors)
        _require(layer.get("type") in ALLOWED_LAYER_TYPES, f"{prefix}.type invalid", errors)
        _require(isinstance(layer.get("source"), str) and layer["source"].strip(), f"{prefix}.source required", errors)
        _require(isinstance(layer.get("license"), str) and layer["license"].strip(), f"{prefix}.license required", errors)
        features = layer.get("features", [])
        if not isinstance(features, list):
            errors.append(f"{prefix}.features must be a list")
            continue
        for j, feat in enumerate(features):
            fp = f"{prefix}.features[{j}]"
            if not isinstance(feat, dict):
                errors.append(f"{fp} must be an object")
                continue
            _require(isinstance(feat.get("id"), str) and feat["id"].strip(), f"{fp}.id required", errors)
            _require(isinstance(feat.get("source"), str) and feat["source"].strip(), f"{fp}.source required", errors)
            _require(isinstance(feat.get("license"), str) and feat["license"].strip(), f"{fp}.license required", errors)
            geom = feat.get("geometry")
            if not isinstance(geom, dict) or "type" not in geom:
                errors.append(f"{fp}.geometry.type required")
                continue
            gtype = geom["type"]
            if gtype == "point":
                coords = geom.get("coordinates")
                _require(isinstance(coords, list) and len(coords) >= 2, f"{fp} point coordinates", errors)
            elif gtype == "line":
                coords = geom.get("coordinates")
                _require(isinstance(coords, list) and len(coords) >= 2, f"{fp} line coordinates", errors)
            elif gtype == "polygon":
                coords = geom.get("coordinates")
                _require(isinstance(coords, list) and len(coords) >= 3, f"{fp} polygon coordinates", errors)
            elif gtype == "network":
                _require(isinstance(geom.get("nodes"), list), f"{fp} network.nodes", errors)
                _require(isinstance(geom.get("edges"), list), f"{fp} network.edges", errors)
            elif gtype == "particles":
                _require(isinstance(geom.get("items"), list), f"{fp} particles.items", errors)

    return errors


def validate_file(path):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_document(doc)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: validate_layer.py layer.json", file=sys.stderr)
        sys.exit(2)
    errs = validate_file(sys.argv[1])
    if errs:
        print("INVALID")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print("OK")
