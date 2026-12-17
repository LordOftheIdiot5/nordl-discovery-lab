# Nordl maps across One, Live, and Intelligence

This note ties the research GeoEngine / layer stack to the product surfaces already
running on nordl.dev.

Status: architecture for an enormous multi-product system — implement in slices.

---

## What already exists in product

| Surface | URL pattern | Map role today |
|---------|-------------|----------------|
| **Nordl One** | `one.nordl.dev/app` | Dashboards of widgets (Stockwatch series, Nordl Energy balance, fuels). Users add layouts. Maps are a natural **widget type** next to charts. |
| **Nordl Intelligence** | Intelligence map | 3D globe: companies, exchanges, disclosed supply/relationship links, sector colouring. |
| **Nordl Live** | `nordl.dev/live` | Earth now / World in focus: news regions, market markers, ships, space, natural events on a globe. |

These already prove the UX language: dark UI, globe + list, filters, provenance,
“open full map”, multi-source desks.

---

## One layer contract under all of them

```text
Stockwatch ──┐
Energy ──────┤
Live desks ──┼──► nordl.layer.v0 ──► catalog API ──► renderers
Intelligence ┤                         │
MH370 research┤                        ├── planar2d
User pins ───┘                         ├── scene3d
                                       └── globe
```

GeoEngine research code is the **kernel** — not a second product UI.

---

## Case study: MH370 research (customer-facing, careful)

Repo: `nordl-mh370-research` — `CASE-STUDY-MAP-SYSTEM.md` and
`python -m simulator.showcase_map_export`.

**Why:** high public interest; forces provenance, uncertainty, and multi-layer
fusion under scrutiny.

**What we demonstrate (safe claims):**

- Evidence pins with registry-style status
- Residual probability maps after *negative* survey (mass moves; no wreck pin)
- Drift ensembles on the shared vector-field contract
- Same JSON as Energy / Intelligence / One map widgets

**What we never claim in product copy:** aircraft location, unvalidated sonar
hits, or “AI found the plane.”

“Detecting new things” for customers means **gaps, residual structure, and
auditable fusion** — transferable to energy networks and market intelligence.

---

## Nordl One: map as a dashboard widget

| Chart widget | Map widget |
|--------------|------------|
| Series id + range (3M, 6h) | Layer id(s) + view mode |
| Expand / Data & source | Expand → full map |
| Saved layout | Layout + catalog refs |

Draft config: `fixtures/example-map-widget.json`.

---

## Intelligence map ↔ layer model

| UI concept | Layer feature |
|------------|---------------|
| Exchange location | `point` |
| Disclosed link | `line` / network edge |
| Sector colour | properties + theme |
| Unmapped count | catalog metadata only |

---

## Live Earth ↔ layer model

Markets, ships, quakes, news regions, space — each a module layer set with its
own refresh and provenance.

---

## User-placed data

User overlays as `nordl.layer.v0` + ACL; optional placement anchor; calculators
only when explicitly attached.

---

## Implementation order

1. Kernel — layer schema, catalog, viewers, placement (in progress)
2. Globe adapter (prototype in `viewer/globe.html`)
3. One map widget
4. Publish hooks (Energy, Stockwatch, Live, MH370 showcase)
5. User overlays + policy filter

---

## Related files

- `MAP-SYSTEM.md`, `LAYER-SCHEMA.md`
- `geoengine/`, `viewer/`
- MH370: `CASE-STUDY-MAP-SYSTEM.md`, `simulator/showcase_map_export.py`
