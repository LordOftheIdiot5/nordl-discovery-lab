# GeoEngine prototype

Standard-library Python synthetic baseline for Nordl spatial work.

Run tests from repository root:

```bash
python -m unittest discover -s shared/geoengine -v
```

## What exists

| Module | Role |
|--------|------|
| `core.py` | `Terrain` — elevation grid, mesh, connected-water inundation |
| `fields.py` | `GridVectorField`, `constant_field` — velocity / current / flow fields |
| `scenario.py` | Deterministic water-level scenario comparison |
| `raster.py` | Optional GeoTIFF loader (strict projected metric CRS) |
| `export.py` | Local-coordinate OBJ export |
| `demo.py` | Synthetic Studio dataset generator |

Mesh coordinates are **local metric offsets**, not georeferenced by default.
Connected water is static four-neighbour inundation, not hydrodynamics.

## Vector field contract

Any field used by advection or flow tools must support:

```text
field(t, x, y) -> (u, v)   # metres, seconds, m/s
```

`GridVectorField` stores a regular u/v grid and is callable with that signature.
See `../SPATIAL-PRIMITIVES.md` for the shared Nordl interface (dashboard layers,
energy networks, MH370 drift, etc.).

## Limits (intentional)

- No real terrain, CRS transformation, datum conversion or production raster pipeline yet.
- Nearest-neighbour sampling only on grids (bilinear planned).
- No paid services or mandatory external dependencies for the core path.

See `ROADMAP.md` for G01–G10 milestones.
