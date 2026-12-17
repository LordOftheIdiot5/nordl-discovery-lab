# GeoEngine prototype

Standard-library Python synthetic baseline for Nordl spatial work.

Run tests from repository root:

```bash
python -m unittest discover -s shared/geoengine -v
```

Combined drift demo:

```bash
python shared/geoengine/demo_drift.py /tmp/nordl-drift-demo
```

Writes `particles.geojson`, `layer.json` (nordl.layer.v0), and `summary.json`.

Example energy overlay for dashboards: `../fixtures/example-energy-layer.json`.

## What exists

| Module | Role |
|--------|------|
| `core.py` | `Terrain` — elevation grid, mesh, connected-water inundation |
| `fields.py` | `GridVectorField`, `constant_field` — velocity / current / flow fields |
| `network.py` | `Network` — connectivity, components, demo tree flow allocation |
| `scenario.py` | Deterministic water-level scenario comparison |
| `raster.py` | Optional GeoTIFF loader (strict projected metric CRS) |
| `export.py` | Local-coordinate OBJ export |
| `demo.py` | Synthetic Studio terrain dataset |
| `demo_drift.py` | Synthetic current grid → particle tracks → GeoJSON / layer export |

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

## Limits (intentional)

- No real terrain, CRS transformation, datum conversion or production raster pipeline yet.
- Out-of-domain samples raise (no silent extrapolation).
- No paid services or mandatory external dependencies for the core path.

See `ROADMAP.md` for G01–G10 milestones.
