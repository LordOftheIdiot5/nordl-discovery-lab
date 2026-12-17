# Map viewer improvements (research stack vs Nordl Energy)

## Status in discovery-lab viewers

| Item | Status |
|------|--------|
| Basemap under planar | **done** — Leaflet + Carto Dark (`Geo basemap` button; needs placement) |
| Click → feature panel | **done** — right-hand detail panel |
| Clustering | **done** — toggle when ≥12 points |
| Time scrubber | **done** — appears when particle `t` values exist |
| Globe labels | partial — status/fly-to; CSS2D labels still open |
| Planar + globe split | **done** — `split.html` |
| Nordl dark theme tokens | **done** — `theme.css` |
| Site-scale globe exaggeration | **done** — earlier |

## Pull & run

```powershell
cd C:\Users\nordl\nordl-discovery-lab
git pull
# catalog still on 9876; viewer http server on 5500
# open http://127.0.0.1:5500/index.html
# try: Local vs Geo basemap, click features, split.html
```

## Still later (product quality)

- Globe CSS2D / HTML labels on nodes
- Smarter clustering (zoom-dependent)
- Full Energy plant count performance
- Live Energy export into catalog
- One embedded widget with ACL

Display exaggeration on globe is view-only; stored coordinates stay metric.
