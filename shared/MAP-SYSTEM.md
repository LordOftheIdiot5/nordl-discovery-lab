# Nordl Map System

Goal: one **owned** geo stack for Nordl — easier to use than stitching commercial
map products, with the same layer contract across Stockwatch intelligence maps,
Energy Atlas, MH370 drift, Sentinel evidence, and user overlays.

Status: research prototype. Not a replacement claim for production GIS yet.

---

## Design principles

1. **Layers first, basemap second.** Data lives in `nordl.layer.v0` documents.
   Views (flat 2D, local 3D, globe) are renderers over the same layers.
2. **Provenance is mandatory.** Every feature carries source + license.
3. **No silent invention.** Missing geometry or attributes stay missing.
4. **Domain isolation with optional join.** Energy and drift can share a local
   metric scene; stocks intelligence may use projected or geographic domains
   and only join when CRS + rights allow.
5. **Calculations are modules, not the viewer.** Flow allocation, advection,
   and future intelligence scoring write *result layers*; the map only draws.

---

## View modes (one contract, many cameras)

| Mode | When | Renderer path |
|------|------|----------------|
| `planar2d` | Local metric or projected engineering views | Canvas / SVG / MapLibre (projected) |
| `scene3d` | Terrain mesh, infrastructure extrusion, local site | Three.js / glTF from GeoEngine |
| `globe` | Planetary / country / maritime context | Globe (e.g. MapLibre globe or custom) |

Layer documents declare optional `views_preferred`: list of modes that make
sense. Renderers ignore layers that are not meaningful in their mode (e.g.
local-metre feeder on a globe without a placement transform).

Placement transform (future):

```text
layer.domain + optional anchor (lon, lat, heading) → world pose
```

Until anchors exist, local_metric layers stay in planar2d / local scene3d only.

---

## Catalog + thin API

`nordl.catalog.v0` lists datasets the dashboard can fetch:

```json
{
  "schema": "nordl.catalog.v0",
  "title": "Nordl map catalog",
  "datasets": [
    {
      "id": "demo-combined-v0",
      "title": "Combined energy + drift demo",
      "path": "combined/layer.json",
      "domains": ["energy", "maritime"],
      "views_preferred": ["planar2d", "scene3d"],
      "source": "synthetic demo",
      "license": "original"
    }
  ]
}
```

HTTP (local research server):

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | Liveness |
| GET | `/api/catalog` | Full catalog |
| GET | `/api/layers` | Dataset summaries |
| GET | `/api/layers/{id}` | Full `nordl.layer.v0` document |

No auth in the prototype server. Production needs Nordl Access / policy gates.

---

## Connecting Stockwatch-style intelligence maps

Stockwatch company relationship / intelligence maps are **one consumer** of the
same layer model:

| Stockwatch concept | Map system layer |
|--------------------|------------------|
| Issuer pin | `point` feature with issuer id |
| Ownership / contract edge | `line` or `network` edge with evidence properties |
| Evidence gap | feature property + optional style_hint |
| Sector filter | client-side filter on properties |

Do **not** embed Stockwatch business logic in GeoEngine. Export or publish a
`nordl.layer.v0` snapshot (or live API later) so the map system stays generic.

Same pattern for Sentinel evidence, Energy projects, and user-drawn overlays.

---

## Why this can be easier than “all map services”

Commercial stacks optimize general GIS. Nordl optimizes:

- **One JSON contract** from research scripts to dashboard
- **Calculation modules** (drift, feeder flows, later load-flow) that emit layers
- **Explicit rights** so public pages never leak sensitive archaeology or
  unvalidated MH370 claims
- **View switching** without re-modelling data
- **Offline-first demos** (canvas viewer + static catalog)

External services (MapLibre, globe tiles, geocoders) remain **optional adapters**,
not the source of truth.

---

## Implementation map

| Piece | Location |
|-------|----------|
| Layer schema | `shared/LAYER-SCHEMA.md` |
| Spatial primitives | `shared/SPATIAL-PRIMITIVES.md` |
| GeoEngine core | `shared/geoengine/` |
| Combined demo | `shared/geoengine/demo_combined.py` |
| Catalog builder | `shared/geoengine/catalog.py` |
| Thin API server | `shared/geoengine/serve_catalog.py` |
| Planar viewer | `shared/viewer/index.html` |
| Architecture (this file) | `shared/MAP-SYSTEM.md` |

---

## Next engineering steps

1. Anchor / CRS placement so local layers can appear on a globe.
2. Three.js scene3d path from GeoEngine mesh + network.
3. Live publish hook from Stockwatch intelligence export.
4. Policy filter for public vs private layer sets.
