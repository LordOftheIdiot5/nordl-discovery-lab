# Nordl GeoEngine - proposed product architecture

Status: research prototype proposal, not a commercial release.
See also `../MAP-SYSTEM.md` for view modes and dashboard integration.

## Architecture
- Ingestion adapters: historical maps, LiDAR, geology, bathymetry, vector layers, time series.
- Canonical metadata: source, license, CRS, vertical datum, epoch, uncertainty, checksum.
- Core: terrain, scenarios, vector fields, network graphs, layer merge, catalog API.
- Views: planar2d (canvas), scene3d (future Three.js), globe (future, with anchors).
- Outputs: GeoJSON, layer.json, catalog.json; optional MapLibre / globe adapters later.
- Local-first; commercial licensing and auth are separate decisions.

## Applications
Historical Earth (DL001), Energy Atlas, Stockwatch intelligence maps (export to layers),
maritime / MH370 drift, Sentinel evidence, user overlays. Domain logic stays outside
the core; everything publishes `nordl.layer.v0`.

## Milestones
G01 contracts + fixtures — started;
G02 raster ingestion; G03 CRS / datum; G04 terrain mesh; G05 scenarios;
G05b fields + network — **done (demo level)**;
G06 uncertainty;
G07 exports + validate_layer + combined demo — **started**;
G08 planar viewer + **catalog API** — **started**; scene3d / globe next;
G09 benchmarks;
G10 product / license review.

## DL001
V01–V14 as before. No actual terrain acquired yet.
