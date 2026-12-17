# Nordl Map Layer Schema (draft)

Minimal JSON contract so dashboards, Energy Atlas, MH370, Sentinel and
user-supplied content can share one map system.

Status: research draft. Not a frozen API.

---

## Design rules

1. **Geometry and calculation stay separate from style.**
2. Every feature and layer carries **source** + **license** (and optional validity window).
3. Coordinates are either local metric metres (with an explicit domain) or a declared CRS.
4. Missing data is explicit; do not invent values.
5. Network / flow attributes are optional hints for calculators, not operational advice.

---

## Top-level document

```json
{
  "schema": "nordl.layer.v0",
  "id": "example-energy-overlay",
  "title": "Example distribution feeders",
  "domain": {
    "kind": "local_metric",
    "unit": "m",
    "axis": "x_east_y_north",
    "crs": null,
    "origin_note": "Synthetic local domain for demos"
  },
  "source": "synthetic fixture",
  "license": "original",
  "layers": []
}
```

`domain.kind` values: `local_metric` | `projected_crs`  
When `projected_crs`, set `crs` to an EPSG or WKT string and document units.

---

## Layer object

```json
{
  "id": "feeders",
  "title": "11 kV feeders",
  "type": "line",
  "source": "synthetic fixture",
  "license": "original",
  "valid_from": null,
  "valid_to": null,
  "style_hint": {
    "color": "#e67e22",
    "width": 2
  },
  "features": []
}
```

### `type`

| type | geometry | typical use |
|------|----------|-------------|
| `point` | `[x, y]` or `[x, y, z]` | substations, debris reports, evidence pins |
| `line` | `[[x,y], ...]` | power lines, cables, routes |
| `polygon` | closed ring `[[x,y], ...]` | search boxes, parcels (public-safe only) |
| `network` | nodes + edges | transformers + lines with connectivity |
| `particles` | list of `{id, x, y, t?}` | drift ensembles |
| `raster_ref` | reference only | link to Terrain / GridVectorField assets |
| `field_ref` | reference only | current / flow field id |

`style_hint` is optional and never required for calculations.

---

## Feature examples

### Point

```json
{
  "id": "tx-12",
  "geometry": { "type": "point", "coordinates": [120.0, 40.0] },
  "properties": {
    "label": "Transformer 12",
    "rating_kva": 500,
    "status": "in_service"
  },
  "source": "synthetic fixture",
  "license": "original"
}
```

### Line

```json
{
  "id": "feeder-a",
  "geometry": {
    "type": "line",
    "coordinates": [[0, 0], [50, 10], [120, 40]]
  },
  "properties": {
    "voltage_kv": 11,
    "conductor": "demo"
  },
  "source": "synthetic fixture",
  "license": "original"
}
```

### Network (for later flow calculation)

```json
{
  "id": "dist-net-1",
  "geometry": {
    "type": "network",
    "nodes": [
      { "id": "n1", "coordinates": [0, 0], "kind": "source" },
      { "id": "n2", "coordinates": [120, 40], "kind": "load" }
    ],
    "edges": [
      { "id": "e1", "from": "n1", "to": "n2", "properties": { "r_ohm": 0.2 } }
    ]
  },
  "properties": { "purpose": "demo connectivity only" },
  "source": "synthetic fixture",
  "license": "original"
}
```

### Particles (MH370-style drift output)

```json
{
  "id": "ensemble-001",
  "geometry": {
    "type": "particles",
    "items": [
      { "id": "p0", "coordinates": [10.0, 5.0], "t": 0 },
      { "id": "p0", "coordinates": [30.0, 5.0], "t": 20 }
    ]
  },
  "properties": {
    "field": "synthetic-current-v0",
    "note": "Synthetic validation only; no location claim"
  },
  "source": "synthetic fixture",
  "license": "original"
}
```

---

## Calculation hooks (optional properties)

Calculators may look for known keys; absence means "not available":

| key | meaning |
|-----|---------|
| `voltage_kv` | line nominal voltage |
| `rating_kva` | transformer rating |
| `r_ohm` / `x_ohm` | simple branch impedance |
| `flow_mw` | reported or computed active power (never invent) |
| `detection_prob` | survey detection probability for residual updates |

Results of calculations should be written as a **new layer** (or feature properties
with their own `source`) rather than silently overwriting inputs.

---

## Viewer expectations

- Dashboard may filter by `type`, `id`, time validity and free-text properties.
- Unknown property keys must be ignored, not rejected.
- `style_hint` may be overridden by the user theme.
- Public builds must strip layers marked sensitive or lacking license review.

---

## Versioning

- `nordl.layer.v0` — this draft
- Breaking changes bump the schema id; readers should ignore unknown fields
  where possible.

Related: `SPATIAL-PRIMITIVES.md`, GeoEngine `fields.py` / `core.py`.
