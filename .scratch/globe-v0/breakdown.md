# Globe v0: ticket breakdown

Source spec: [Any life in those trees? — globe v0 spec](https://claude.ai/artifact/7PTbRVWX8VWgTddzzs8HC2)

Drafted with Matt Pocock's `to-tickets` skill: tracer-bullet vertical slices, each with its blocking edges.
Tracker: GitHub issues in this repo, native "blocked by" links, labels `ready-for-agent` (AFK) and `ready-for-human` (HITL).

Decisions since the first draft:
- The pipeline lands on its own first (01), then the first browser slice (03).
- Canopy Height Maps v2 is CC BY 4.0: no licence ticket; attribution goes in the app's attribution line.
- Basemap: discrete, no administrative boundaries, countries or labels. Proposed: hillshade from an open elevation model plus water from WorldCover in the ground view; a boundary-free shaded-relief raster on the globe.
- Two prototypes added: MapLibre's own globe versus the Globe.gl hand-off (06), and the chosen look on a real site (08).

| # | Title | Type | Blocked by | What it delivers |
|---|-------|------|------------|------------------|
| 01 | Pipeline: cell states for the Toronto ravine | AFK | None | From a provisional ravine boundary, a Python command pulls ESA WorldCover and Canopy Height Maps v2, applies the FAO height, cover and land-use rules per 10 m cell, and writes cell states (Agree: forest, Agree: not forest, Erased by use, Counted by rule), raster tiles, a summary JSON and a quick-look PNG. Rules tested on small synthetic rasters. |
| 02 | Choose the three sites and draw their boundaries | HITL | None | Ravine (ideally in an Environmentally Significant Area), Christmas tree farm, shade-grown coffee partner site; a GeoJSON boundary about 1 km across for each; a land-use label per site with its documented source. |
| 03 | First browser slice: Toronto disagreement map | AFK | 01 | A Vite + MapLibre ground view shows the pipeline's Disagreement layer for the ravine with a legend and the attribution line (ESA WorldCover; Canopy Height Maps v2 by WRI and Meta, CC BY 4.0). Runs locally. |
| 04 | "Too small, too thin" cell state | AFK | 03 | The FAO area and width rule (patch over 0.5 ha, strips over 20 m wide) in the pipeline; the new state on the map and its share in the summary JSON. |
| 05 | Layer toggles and verdict header | AFK | 03 | Toggles FAO · Satellite · Canopy height · Disagreement (default Disagreement). Hovering a cell shows its three labels, e.g. "FAO: not forest (urban) · Satellite: tree cover · Canopy: 18 m". States plainly that land use was set by hand. |
| 06 | Prototype: MapLibre globe versus Globe.gl hand-off | HITL | 03 | Two throwaway versions of orbit-to-ground on the ravine data: MapLibre v5's globe projection as one continuous map, and Globe.gl handing off to MapLibre. Compared for the chosen soft look, smoothness on a phone and code size; decision recorded. |
| 07 | Orbit view and the dive | AFK | 06 | The approach chosen in 06: dark Earth on a boundary-free shaded relief, the chosen soft look, the question "Any life in those trees?", markers from a site list, hover shows the FAO verdict only, click flies down to the ground view, "Back to orbit", near-still rotation paused in the ground view. |
| 08 | Prototype: the chosen look on the ravine | HITL | 03 | The "Chosen look" settings from the shader lab on real ravine cells: soft on the globe, hardening to 10 m pixels as the visitor zooms in. Gradual fade versus snap tried and decided; one or two scanned textures tried if available. |
| 09 | Slow drift and official visual language | AFK | 04, 05, 08 | Slow flicker (about 0.05 Hz) on "Erased by use" and "Too small, too thin"; soft-to-hard pixels on zoom as decided in 08; "Counted by rule" flat and still; static hatch under `prefers-reduced-motion`; cold palette, dither, grain, monospace labels for the official layers. |
| 10 | All three sites on the globe | AFK | 02, 07 | Pipeline runs for the real boundaries; three markers with FAO verdicts matching the spec's sites table; the plantation shows "Counted by rule"; any site where WorldCover differs from the expected "Tree cover" is flagged. |
| 11 | Hillshade and water basemap | AFK | 03 | Pipeline renders a quiet hillshade from an open elevation model plus WorldCover permanent water for each site, under the data layers: no roads, labels or boundaries. Elevation source licence confirmed and added to the attribution line. |
| 12 | Toronto protection outline | AFK | 05 | Environmentally Significant Area / ravine protection boundary on the Toronto ground view. (The spec lists this source but no toggle for it.) |
| 13 | Field capture and handmade textures | HITL | 02 | Dawn recordings at the ravine and tree farm in the same week with the same recorder, three photos each, one steward story with signed consent, coffee partner asked for material; bark rubbings, leaf slit-scans or prints from each Ontario site, scanned. |
| 14 | Ground drawer with placeholder material | AFK | 07 | Drawer with field recording (Web Audio, starts quietly, fades in as the ground view opens, fades to near-silence when switching sites), three photos, story audio plus transcript, captions. A site with no sound is handled. |
| 15 | Real ground material in the drawer | AFK | 13, 14 | Recordings as Opus/AAC ~96 kbps loopable, photos as WebP 1600 px, transcripts; sensitive locations blurred to site level; coffee site data-only if no partner material. |
| 16 | Phone layout | AFK | 09, 14 | Works on a phone in portrait: globe, ground view, toggles, and the drawer as a bottom sheet. |
| 17 | Public link | HITL | 03 | Static site deployed from the public repo on every push to the main branch, with the attribution line. |
| 18 | Visitor test and fixes | HITL | 10, 15, 16, 17 | Three first-time visitors and one steward; the top three confusions filed as follow-up tickets. |

## Look decision (from the shader lab)

Chosen settings in [Globe shader knobs](https://claude.ai/artifact/Ab2V7q4SsUXu8DjsyeLjqv), preset "Chosen look":

```json
{"cell":260,"hz":0.05,"desync":0.6,"warp":1.2,"soft":0.97,"glitch":0,"rgb":0.004,"dither":0.75,"grain":0.3,"warm":0,"glow":0.07,"rot":0.01}
```

What it means for the tickets:
- Fine, heavily warped, soft-edged cells on the globe: organic shapes, not a visible 10 m grid (06).
- Decided: soft on the globe, hard pixels in the ground view. The ground view blends from soft to hard 10 m pixels as the visitor zooms in, so the accounting grid shows only up close (07).
- Flicker at 0.05 Hz (one switch every 20 s), not the spec's 1–2 Hz: disagreement reads as slow drift. Spec change for ticket 07.
- No glitch tear; only a faint colour split, strong dither and heavy grain carry the "glitch" (07).
- Cold palette, almost no atmosphere, near-still rotation (06).
