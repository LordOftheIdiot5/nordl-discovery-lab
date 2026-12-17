# Map viewer improvements (research stack vs Nordl Energy)

You now have **catalog → planar → globe** working. Production Energy (plant dots,
zones, side panels) is years of product polish. This list is the gap, in order.

## Already true

- Shared `nordl.layer.v0` + catalog API
- Planar network with flows / layer toggles
- Globe placement + site-scale display exaggeration
- File-drop publish without touching One/Energy apps

## Next (high leverage, still in discovery-lab)

| Priority | Item | Why |
|----------|------|-----|
| 1 | **Geographic basemap** (MapLibre or static tiles) under planar when CRS/lonlat exists | Energy overview readability |
| 2 | **Click → feature panel** (id, kind, flow, source, license) | Matches Energy side cards |
| 3 | **Cluster / density** for 1000+ points | Plant atlas scale |
| 4 | **Time / scenario scrubber** | Wind, balance, drift frames |
| 5 | **Globe labels** (CSS2D) + selected highlight | Site names on sphere |
| 6 | **Split view** planar detail + globe context | Feeder + country |
| 7 | **Style themes** (`nordl-dark` tokens) | Visual parity with Energy |

## Later (product systems)

- Live Energy export of plants/zones → layer JSON on a schedule
- One map widget embedding the same catalog client
- ACL on catalog endpoints
- True CRS / national grid transforms (not only local metric + placement)

## Design rules

- Display exaggeration on globe is **view-only**; never rewrite stored coordinates.
- Provenance stays on every feature.
- Domain apps publish layers; viewers only render.

## Refresh local clone

```powershell
cd C:\Users\nordl\nordl-discovery-lab
git pull
# hard-refresh browser (Ctrl+F5) on globe.html / index.html
```
