# GeoEngine prototype

Standard-library Python synthetic baseline for Nordl spatial work.

Run tests from repository root:

```bash
python -m unittest discover -s shared/geoengine -v
```

## Demos

```bash
# Drift particles → GeoJSON + layer.json
python shared/geoengine/demo_drift.py /tmp/nordl-drift-demo

# Energy feeder Network → layer.json with demo flows
python shared/geoengine/demo_energy.py /tmp/nordl-energy-demo

# Validate a layer document
python shared/geoengine/validate_layer.py /tmp/nordl-energy-demo/layer.json
```

Offline viewer (open in a browser, then choose a `layer.json` file):

- `shared/viewer/index.html`

Example static fixture: `shared/fixtures/example-energy-layer.json`.

## What exists

| Module | Role |
|--------|------|
| `core.py` | `Terrain` — elevation grid, mesh, connected-water inundation |
| `fields.py` | `GridVectorField`, `constant_field` — velocity / current / flow fields |
| `network.py` | `Network` — connectivity, components, demo tree flow allocation |
| `scenario.py` | Deterministic water-level scenario comparison |
| `raster.py` | Optional GeoTIFF loader (strict projected metric CRS) |
| `export.py` | Local-coordinate OBJ export |
| `validate_layer.py` | Structural checks for `nordl.layer.v0` |
| `demo.py` | Synthetic Studio terrain dataset |
| `demo_drift.py` | Current grid → particle tracks → GeoJSON / layer export |
| `demo_energy.py` | Feeder network → layer.json with flow labels |

Mesh coordinates are **local metric offsets**, not georeferenced by default.
Connected water is static four-neighbour inundation, not hydrodynamics.
Network flow allocation is a **tree illustration only**, not power-system analysis.

## Vector field contract

Any field used by advection or flow tools must support:

```text
field(t, x, y) -> (u, v)   # metres, seconds, m/s
```

`GridVectorField` stores a regular u/v grid and is callable with that signature.
Default interpolation is **bilinear**; set `interpolation="nearest"` for nearest-neighbour.

Shared docs:

- `../SPATIAL-PRIMITIVES.md` — core interface (Terrain, fields, advection, layers)
- `../LAYER-SCHEMA.md` — dashboard / user overlay JSON (`nordl.layer.v0`)
- `../viewer/index.html` — minimal canvas viewer for local-metric layers

## Limits (intentional)

- No real terrain, CRS transformation, datum conversion or production raster pipeline yet.
- Out-of-domain samples raise (no silent extrapolation).
- Viewer is local-metric only (not MapLibre / WGS84).
- No paid services or mandatory external dependencies for the core path.

See `ROADMAP.md` for G01–G10 milestones.
