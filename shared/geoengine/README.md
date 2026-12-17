# GeoEngine prototype

Standard-library Python synthetic baseline for Nordl spatial work.

Full map-system architecture (2D / 3D / globe, catalog, intelligence overlays):
`../MAP-SYSTEM.md`.

```bash
python -m unittest discover -s shared/geoengine -v
```

## End-to-end

```bash
python shared/geoengine/demo_combined.py /tmp/nordl-map-demo
python shared/geoengine/serve_catalog.py /tmp/nordl-map-demo --port 8765
```

Viewers (open in a browser):

- `shared/viewer/index.html` — planar2d (file or API)
- `shared/viewer/scene3d.html` — local 3D site (Three.js, file or API)

API: `/api/health`, `/api/catalog`, `/api/layers`, `/api/layers/{id}`

## Modules

| Module | Role |
|--------|------|
| `core.py` | Terrain mesh + inundation |
| `fields.py` | Vector / current fields |
| `network.py` | Graphs + demo tree flows |
| `placement.py` | Local metric ↔ lon/lat anchors |
| `intelligence_export.py` | Issuer/relationship graph → layer.json |
| `catalog.py` / `serve_catalog.py` | Dataset index + HTTP API |
| `demo_combined.py` | Energy + drift + placement |
| `validate_layer.py` | Structural layer checks |

## Intelligence export (Stockwatch pattern)

```python
from intelligence_export import export_intelligence_layer
doc = export_intelligence_layer(
    [{"id": "a", "label": "Issuer A", "sector": "energy"}],
    [{"from": "a", "to": "b", "kind": "contract"}],  # include all issuers
    source="stockwatch-export",
    license="original",
)
```

## Limits

- Placement uses small-site equirectangular math, not full geodesy.
- Demo anchors are synthetic, not real facilities.
- Scene3d is local frame only; globe still needs a map adapter.
- Catalog server has no auth (research).
