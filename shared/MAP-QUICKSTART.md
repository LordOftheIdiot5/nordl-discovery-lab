# Nordl map stack — quickstart

## 1. Publish demo catalog (Energy + Intelligence + Maritime)

```bash
cd nordl-discovery-lab
python shared/geoengine/publish_production_demo.py /tmp/nordl-prod-catalog
python shared/geoengine/serve_catalog.py /tmp/nordl-prod-catalog --port 8765
```

Open `shared/viewer/map_widget.html` in a browser.

Datasets:

| id | Module |
|----|--------|
| `energy-sites-snapshot-v0` | Energy feeder |
| `intelligence-snapshot-v0` | Relationships |
| `maritime-investigation-snapshot-v0` | Residual / attention (method demo) |

## 2. Optional: merge MH370 registry export

```bash
# in nordl-mh370-research
python -m evidence.export_registry_layers /tmp/mh370-registry-map

# in discovery-lab
python shared/geoengine/merge_catalog.py /tmp/nordl-prod-catalog \
  --layer /tmp/mh370-registry-map/layer.json
# restart serve_catalog if already running
```

Or in one publish step:

```bash
python shared/geoengine/publish_production_demo.py /tmp/nordl-prod-catalog \
  --import-layer /tmp/mh370-registry-map/layer.json
```

## 3. Full viewers

- `viewer/index.html` — planar2d
- `viewer/scene3d.html` — local 3D
- `viewer/globe.html` — placement → sphere

Widget “Expand” opens planar/globe with `?api=&dataset=` query params (viewers may ignore until wired).

## 4. Production intent

Replace synthetic builders with live Energy / Stockwatch / Live desk exporters that write the same `nordl.layer.v0` files into a catalog directory (or object store) behind the same API + ACL.
