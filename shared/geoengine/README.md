# GeoEngine prototype

Standard-library Python synthetic baseline for Nordl spatial work.

Architecture for the full map system (2D / 3D / globe, catalog API, Stockwatch-style
intelligence overlays): see `../MAP-SYSTEM.md`.

```bash
python -m unittest discover -s shared/geoengine -v
```

## End-to-end demo (combined energy + drift)

```bash
python shared/geoengine/demo_combined.py /tmp/nordl-map-demo
python shared/geoengine/serve_catalog.py /tmp/nordl-map-demo --port 8765
# open shared/viewer/index.html → List layers → Open selected
# or load /tmp/nordl-map-demo/layer.json from the file picker
```

API:

- `GET /api/health`
- `GET /api/catalog`
- `GET /api/layers`
- `GET /api/layers/{id}`

## Other demos

```bash
python shared/geoengine/demo_drift.py /tmp/nordl-drift-demo
python shared/geoengine/demo_energy.py /tmp/nordl-energy-demo
python shared/geoengine/validate_layer.py /tmp/nordl-map-demo/layer.json
```

Fixtures:

- `shared/fixtures/example-energy-layer.json`
- `shared/fixtures/example-intelligence-layer.json` (Stockwatch-like relationship sketch)

## What exists

| Module | Role |
|--------|------|
| `core.py` | Terrain mesh + inundation |
| `fields.py` | Vector / current fields |
| `network.py` | Graphs + demo tree flows |
| `catalog.py` / `serve_catalog.py` | Dataset index + thin HTTP API |
| `demo_combined.py` | Multi-layer energy + drift document |
| `demo_energy.py` / `demo_drift.py` | Domain demos |
| `validate_layer.py` | `nordl.layer.v0` checks |
| `../viewer/index.html` | Planar2d viewer (file + API) |

## Limits

- Local-metric planar viewer first; scene3d / globe need placement anchors (documented in MAP-SYSTEM).
- Demo flows are not operational power analysis; drift is synthetic only.
- Catalog server has no auth (research use).
