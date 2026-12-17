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

Everything spatial should eventually **publish or consume** `nordl.layer.v0`
(and list in `nordl.catalog.v0`), whether the pixels are a One widget, Live Earth,
or Intelligence full map.

```text
Stockwatch ──┐
Energy ──────┤
Live desks ──┼──► nordl.layer.v0 ──► catalog API ──► renderers
Intelligence ┤                         │
User pins ───┘                         ├── planar2d (site / engineering)
                                       ├── scene3d  (local 3D)
                                       └── globe    (Live / Intelligence / One map widget)
```

GeoEngine research code (`shared/geoengine`, `shared/viewer`) is the **kernel**:
fields, networks, placement, validation, demos — not a second product UI.

---

## Nordl One: map as a dashboard widget

Users already compose **Daily overview** from Stockwatch + Energy cards.
A map widget should behave like those cards:

| Chart widget | Map widget |
|--------------|------------|
| Series id + range (3M, 6h) | Layer id(s) + view mode |
| Expand / Data & source | Expand → full map (Live/Intelligence style) |
| Saved to account layout | Same layout store + layer catalog refs |

**Widget config (draft):**

```json
{
  "type": "nordl.map",
  "title": "Finland grid context",
  "view": "globe",
  "layers": ["energy-fi-balance-sites", "user-overlay-12"],
  "catalog": "account-or-org default",
  "filters": { "modules": ["energy"] },
  "placement": null
}
```

- **Read-only layers** from Nordl Energy / Stockwatch / Live feeds.
- **User layers** — draw or upload points/lines (same schema), stored with license
  and visibility (private / org / public).
- **No invented geometry** — if a series has no coordinates, show a pin only after
  explicit placement or a published site register.

---

## Intelligence map ↔ layer model

Intelligence “Companies and supply links” is already a globe of:

- exchange / company **points**
- relationship **lines** (goods, services, financing, …)
- filters (sector, link type, motion)

That maps 1:1 to `intelligence_export.py` + `nordl.layer.v0`:

| UI concept | Layer feature |
|------------|---------------|
| Exchange location | `point` + properties |
| Disclosed link | `line` or `network` edge + `kind` / evidence |
| Sector colour | `style_hint` or client theme from `sector` |
| Unmapped count | metadata on catalog entry, not fake coordinates |

Research export is the offline path; production keeps using its live graph but
should **emit the same JSON** for One widgets and for interop.

---

## Live Earth ↔ layer model

Live stacks many desks on one globe (markets, ships, quakes, ISS, news regions).
Each desk is a **module layer set** with its own refresh and provenance:

| Desk | Layer types |
|------|-------------|
| Markets / exchanges | points + optional % move properties |
| Ships | points or tracks (`particles` / line) |
| Earthquakes | points + magnitude |
| News region | polygon or point + story id |
| Space | points + trajectory line |

Catalog entries carry `modules: ["live","markets"]` and `views_preferred: ["globe"]`.

---

## User-placed data (enormous system, controlled growth)

1. User creates overlay in One or full map → features written as `nordl.layer.v0`.
2. Provenance: `source: user:{id}`, license chosen, visibility ACL.
3. Optional **placement anchor** if they work in local metres (plant diagram)
   then pin the site on the globe.
4. Calculations (energy flows, drift) never run on user geometry unless the user
   explicitly attaches a calculator module.

Policy filter (public vs member vs private) sits **in front of** the catalog API.

---

## Implementation order (product-aligned)

1. **Kernel (done / in progress in discovery-lab)** — layer schema, catalog API,
   planar2d, scene3d, placement, intelligence export helper.
2. **Globe adapter** — consume layer JSON + placement; visual language close to
   Live / Intelligence (dark globe, arcs, labels).
3. **One map widget** — embed globe or planar view; config = layer ids from catalog.
4. **Publish hooks** — Energy sites, Stockwatch issuer pins, Live desk snapshots
   → catalog.
5. **User overlays** — create/edit layer, ACL, appear in same widget.

---

## Non-goals for the kernel

- Replacing Live or Intelligence front-ends in one step.
- Embedding Stockwatch scoring or energy dispatch inside GeoEngine.
- Silent geocoding of vague labels into precise coordinates.

---

## Related files

- `MAP-SYSTEM.md` — technical view modes and API
- `LAYER-SCHEMA.md` — JSON contract
- `geoengine/` — primitives, demos, catalog server
- `viewer/` — planar2d + scene3d prototypes
