# Nordl GeoEngine - proposed product architecture

Status: research prototype proposal, not a commercial release.
See also `../MAP-SYSTEM.md` and `../NORDL-MAP-VISION.md`.

## Architecture
- Ingestion adapters: historical maps, LiDAR, geology, bathymetry, vector layers, time series.
- Canonical metadata: source, license, CRS, vertical datum, epoch, uncertainty, checksum.
- Core: terrain, scenarios, vector fields, network graphs, layer merge, catalog API.
- Views: planar2d, scene3d, globe (prototype), **map widget shell** (One-style).
- Outputs: GeoJSON, layer.json, catalog.json.
- Local-first; commercial licensing and auth are separate decisions.

## Applications
Historical Earth (DL001), Energy Atlas, Stockwatch intelligence maps,
maritime / MH370 drift, Sentinel evidence, user overlays. Domain logic stays outside
the core; everything publishes `nordl.layer.v0`.

## Priority execution (max leverage)

1. **Thin production publish path** — `publish_production_demo.py`
   Energy + Intelligence snapshots → one catalog (schema production should emit).
2. **Map widget shell** — `viewer/map_widget.html`
   Read-only catalog client shaped like a Nordl One card.
3. **MH370** — keep ingest → registry → export only; no V21–V30 expansion without
   rights/hashes at OSCAR/GDP standard (see mh370-research MASTER-PLAN).
4. Live hooks later: real Energy/Stockwatch publish into the same catalog API + ACL.

## Milestones
G01 contracts + fixtures — started;
G02 raster ingestion; G03 CRS / datum; G04 terrain mesh; G05 scenarios;
G05b fields + network — **done (demo level)**;
G06 uncertainty;
G07 exports + validate_layer + combined demo — **started**;
G08 planar viewer + catalog API + **publish path + widget shell** — **started**;
G09 benchmarks;
G10 product / license review.

## DL001
V01–V14 as before. No actual terrain acquired yet.
