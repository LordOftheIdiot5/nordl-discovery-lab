# Nordl Spatial Primitives — Interface Contract

Status: research prototype. Shared contract between Discovery Lab (GeoEngine),
MH370 research, future Energy / Sentinel / dashboard map layers, and any
third-party or user-supplied overlays.

No commercial claims. Local-first. Provenance required.

---

## 1. Goals

- One reusable spatial core for Nordl maps and simulations.
- Users and modules can attach their own layers (power lines, transformers,
  drift particles, evidence points, ownership polygons, flow networks, etc.).
- Calculations (inundation, advection, simple network flows) stay separate
  from presentation (dashboard, Three.js / MapLibre viewers).
- Strict provenance and uncertainty so public outputs remain safe and auditable.

## 2. Coordinate convention

| Concept | Convention |
|---------|------------|
| Horizontal | Local metric offsets in metres (x east, y north) unless a projected CRS is explicitly declared |
| Vertical | Explicit vertical datum string; never assume ellipsoidal = orthometric |
| Time | Seconds (float) for dynamics; ISO-8601 for evidence timestamps |
| Velocity | (u, v) in m/s in the same local axes |

Meshes and grids are **not** automatically georeferenced. A CRS + transform
must be carried in metadata when real-world placement is required.

## 3. Core primitives

### 3.1 Terrain (elevation)

- Regular grid of heights (row-major, y then x).
- Required metadata: `spacing_m`, `crs`, `vertical_datum`, `source`, `license`.
- Operations: mesh generation, connected-water inundation (static 4-neighbour).

See `shared/geoengine/core.py`.

### 3.2 VectorField (currents, winds, flows)

Any object usable as a field must support:

```text
field(t, x, y) -> (u, v)
```

- `(x, y)` local metres, `t` seconds, `(u, v)` m/s.
- Must raise on non-finite inputs or out-of-domain samples when the field is bounded.
- Time-independent fields still accept `t` for interface uniformity.

Implementations:

- `constant_field(u, v)` — simple callable
- `GridVectorField` — regular grid with nearest sampling (bilinear later)

See `shared/geoengine/fields.py`.

### 3.3 Advection / transport

Particle integrators consume any VectorField-compatible callable:

```text
advect(field, x, y, duration, step) -> (x_final, y_final)
```

Used by MH370 drift work and future flow-path tools. Synthetic validation only
until calibrated against observations.

### 3.4 Layers (dashboard / user content)

A layer is a named collection of features with:

- `id`, `type` (point / line / polygon / raster / network)
- geometry in the domain coordinates (or explicit CRS)
- attributes (key-value)
- `source`, `license`, optional `valid_from` / `valid_to`
- optional style hints (not mandatory for calculation)

Examples of intended layer types:

| Domain | Example layers |
|--------|----------------|
| Energy | Power lines, transformers, substations, generation sites, flow direction |
| Maritime / MH370 | Drift particles, search boxes, bathymetry, debris reports |
| Historical | Shoreline scenarios, settlement hypotheses (public-safe only) |
| Sentinel | Evidence points, organisation context (no operational targeting) |
| User | Custom overlays the customer draws or imports |

Calculation modules (load flow, connectivity, inundation, advection) read the
canonical geometry + attributes; the dashboard only visualises results.

## 4. Provenance & safety rules

1. Every Terrain, VectorField and published layer must carry `source` and `license`.
2. No sensitive archaeological candidate coordinates in public outputs.
3. No location claims for MH370 (or similar) from unvalidated model output.
4. Missing data must be explicit; never invent values to “complete” a map.
5. Network / flow calculations that affect real infrastructure require separate
   review and must not be presented as operational advice without validation.

## 5. Evolution path (aligned with GeoEngine roadmap)

| Stage | Content |
|-------|---------|
| Now | Synthetic Terrain + GridVectorField + advection contract |
| Next | CRS-aware placement, bilinear sampling, simple network graph primitive |
| Later | Viewer adapters (Three.js / MapLibre), dashboard layer API, optional GDAL |
| Product | License review, multi-tenant layer storage, audited calculation services |

## 6. Repository roles

| Repo | Role |
|------|------|
| `nordl-discovery-lab` | Owns GeoEngine and this contract |
| `nordl-mh370-research` | Consumes VectorField interface for drift |
| Future dashboard / monorepo | Renders layers; does not own the numerical core |

When code is shared across private/public boundaries, prefer a thin stable
interface (this document + the callable contract) over tight package coupling
until packaging and licensing are decided.

---

*Last updated with the introduction of `GridVectorField` and the MH370 advection compatibility path.*
