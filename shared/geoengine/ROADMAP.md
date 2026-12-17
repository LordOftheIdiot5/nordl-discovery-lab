# Nordl GeoEngine - proposed product architecture

Status: research prototype proposal, not a commercial release.

## Architecture
- Ingestion adapters: historical maps, LiDAR, geology, bathymetry, vector layers, time series.
- Canonical metadata: source, license, CRS, vertical datum, epoch, uncertainty, checksum.
- Python/GDAL/Rasterio processing adapters; optional dependencies, no mandatory paid services.
- Core: raster/vector transformations, terrain mesh, scenario comparison, connected inundation, vector fields (currents/flows), simple network graphs, uncertainty.
- Outputs: GeoTIFF, GeoJSON, glTF; QGIS and Blender adapters; canvas / Three.js / MapLibre viewers.
- Local-first execution; cloud deployment and commercial licensing require separate decisions.
- Shared interface: see `../SPATIAL-PRIMITIVES.md` and `../LAYER-SCHEMA.md`.

## Applications
Historical Earth (DL001 pilot), Energy Atlas (power lines, transformers, demo flow allocation), infrastructure, property, maritime / MH370 drift, climate, industrial atlas and SDK. Keep domain logic separate from core. Users and modules attach their own layers; the engine provides geometry, provenance and calculation primitives. Public outputs must exclude sensitive archaeological locations.

## Milestones
G01 contracts and synthetic fixtures (Terrain + GridVectorField + spatial primitives + layer schema — started);
G02 raster ingestion; G03 CRS and vertical datum checks; G04 terrain mesh; G05 scenario engine;
G05b vector-field sampling (**bilinear + nearest done**) and simple network/flow graph (**tree demo allocation done**);
G06 uncertainty;
G07 export adapters (**GeoJSON / layer.json for drift + energy demos; validate_layer.py**);
G08 viewer + dashboard layer API (**offline canvas viewer for local-metric layers started**);
G09 independent benchmark;
G10 product feasibility and license review.

## DL001
V01 literature; V02 terrain; V03 shoreline curves; V04 historical maps; V05 3D model; V06 time slider; V07 comparison; V08 geological corrections; V09 environment; V10 regional maritime simulation; V11 uncertainty; V12 reusable engine; V13 public-safe demo; V14 expert review.
Sources to verify: https://static.ngu.no/upload/Publikasjoner/Skrifter/NGU-Skrifter_89.pdf ; https://github.com/ikaros-arch/sea-level-slider . No actual terrain acquired yet.
