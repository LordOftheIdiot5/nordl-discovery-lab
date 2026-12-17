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
| `planar2d` | Local metric or projected engineering views | `shared/viewer/index.html` |
| `scene3d` | Terrain mesh, infrastructure extrusion, local site | `shared/viewer/scene3d.html` (Three.js) |
| `globe` | Planetary / country / maritime context | Needs placement; MapLibre/globe adapter later |

### Placement anchors

Local-metric documents may include:

```json
"placement": {
  "lon_deg": 5.0,
  "lat_deg": 60.0,
  "heading_deg": 0.0,
  "source": "synthetic demo",
  "license": "original",
  "method": "equirectangular_small_site"
}
```

`shared/geoengine/placement.py` converts local `(x, y)` metres ↔ lon/lat for
small sites. Without placement, layers remain planar2d / local scene3d only.
Demo anchors are **synthetic** and must not be treated as real facility locations.

---

## Catalog + thin API

`nordl.catalog.v0` lists datasets. HTTP research server:

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | Liveness |
| GET | `/api/catalog` | Full catalog |
| GET | `/api/layers` | Dataset summaries |
| GET | `/api/layers/{id}` | Full `nordl.layer.v0` document |

```bash
python shared/geoengine/demo_combined.py /tmp/nordl-map-demo
python shared/geoengine/serve_catalog.py /tmp/nordl-map-demo --port 8765
```

---

## Connecting Stockwatch-style intelligence maps

Use `shared/geoengine/intelligence_export.py`:

```python
from intelligence_export import export_intelligence_layer
doc = export_intelligence_layer(issuers, relationships, source="stockwatch-export", license="...")
```

| Stockwatch concept | Map system layer |
|--------------------|------------------|
| Issuer pin | `point` feature |
| Ownership / contract edge | `line` (or network edge) |
| Evidence gap | feature property |
| Sector filter | client-side property filter |

Do **not** embed Stockwatch business logic in GeoEngine.

---

## Why this can be easier than “all map services”

- One JSON contract from research scripts to dashboard
- Calculation modules emit layers; viewers only render
- Explicit rights / provenance
- View switching without re-modelling data
- Offline-first demos

External services remain **optional adapters**, not the source of truth.

---

## Implementation map

| Piece | Location |
|-------|----------|
| Layer schema | `shared/LAYER-SCHEMA.md` |
| Placement | `shared/geoengine/placement.py` |
| Intelligence export | `shared/geoengine/intelligence_export.py` |
| Combined demo | `shared/geoengine/demo_combined.py` |
| Catalog API | `shared/geoengine/serve_catalog.py` |
| Planar viewer | `shared/viewer/index.html` |
| Scene3d viewer | `shared/viewer/scene3d.html` |
| Architecture | this file |

---

## Next engineering steps

1. Globe adapter that consumes `placement` + layer JSON
2. Terrain mesh into scene3d from GeoEngine `Terrain.mesh()`
3. Stockwatch live export path into catalog
4. Policy filter for public vs private layer sets
