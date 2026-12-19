# Globe v0: proposed ticket breakdown (draft, awaiting review)

Source spec: [Any life in those trees? — globe v0 spec](https://claude.ai/artifact/7PTbRVWX8VWgTddzzs8HC2)

Drafted with Matt Pocock's `to-tickets` skill: tracer-bullet vertical slices, each with its blocking edges.
Not yet published as tickets: step 4 of the skill (review the breakdown) comes first.

`AFK` = ready-for-agent. `HITL` = ready-for-human (fieldwork, licences, accounts, people).

| # | Title | Type | Blocked by | What it delivers |
|---|-------|------|------------|------------------|
| 01 | Tracer bullet: Toronto ravine disagreement map | AFK | None | From a provisional ravine boundary, the pipeline pulls WorldCover and canopy height, applies the FAO height, cover and land-use rules per 10 m cell, writes cell states (Agree: forest, Agree: not forest, Erased by use, Counted by rule), raster tiles and a summary JSON. A minimal Vite + MapLibre ground view shows the Disagreement layer with a legend and the attribution line. Runs locally. |
| 02 | Choose the three sites and draw their boundaries | HITL | None | Ravine (ideally in an Environmentally Significant Area), Christmas tree farm, shade-grown coffee partner site; a GeoJSON boundary about 1 km across for each; a land-use label per site with its documented source. |
| 03 | Confirm licences and choose a basemap | HITL | None | Canopy Height v2 licence confirmed for publishing derived tiles; a satellite basemap whose licence allows use under the ground view. |
| 04 | "Too small, too thin" cell state | AFK | 01 | The FAO area and width rule (patch over 0.5 ha, strips over 20 m wide). The new state appears on the map and its share in the summary JSON. |
| 05 | Layer toggles and verdict header | AFK | 01 | Toggles FAO · Satellite · Canopy height · Disagreement (default Disagreement). Hovering a cell shows its three labels, e.g. "FAO: not forest (urban) · Satellite: tree cover · Canopy: 18 m". States plainly that land use was set by hand. |
| 06 | Orbit view and the dive | AFK | 01 | Globe.gl dark Earth, the question "Any life in those trees?", markers read from a site list, hover shows the FAO verdict only, click flies down, hand-off to the ground view below the hand-off altitude, "Back to orbit", idle rotation paused in the ground view. Globe surface uses the chosen soft look (see Look decision). |
| 07 | Disagreement flicker and official visual language | AFK | 04, 05 | Slow shader flicker (about 0.05 Hz) on "Erased by use" and "Too small, too thin"; cells go from soft to hard 10 m pixels as the visitor zooms into the ground view; "Counted by rule" flat and still; static hatch under `prefers-reduced-motion`; cold palette, hard pixel edges and monospace labels for the official layers. |
| 08 | All three sites on the globe | AFK | 02, 06 | Pipeline runs for the real boundaries; three markers with FAO verdicts matching the spec's sites table; the plantation shows "Counted by rule"; any site where WorldCover differs from the expected "Tree cover" is flagged. |
| 09 | Satellite basemap under the ground view | AFK | 03, 05 | The chosen basemap under the data layers, with its attribution. |
| 10 | Toronto protection outline | AFK | 05 | Environmentally Significant Area / ravine protection boundary drawn on the Toronto ground view. (Open question: the spec lists this source but no toggle for it.) |
| 11 | Field capture at the two Ontario sites | HITL | 02 | Dawn recordings at the ravine and the tree farm in the same week with the same recorder, three photos each, one steward story with signed consent, coffee partner asked for material. |
| 12 | Ground drawer with placeholder material | AFK | 06 | Drawer with field recording (Web Audio, starts quietly, fades in as the ground view opens, fades to near-silence when switching sites), three photos, story audio plus transcript, captions. A site with no sound is handled. |
| 13 | Real ground material in the drawer | AFK | 11, 12 | Recordings as Opus/AAC ~96 kbps loopable, photos as WebP 1600 px, transcripts; sensitive locations blurred to site level; coffee site data-only if no partner material. |
| 14 | Phone layout | AFK | 07, 12 | Works on a phone in portrait: globe, ground view, toggles, and the drawer as a bottom sheet. |
| 15 | Public link | HITL | 01, 03 | Static site deployed from the public repo on every push to the main branch, with the attribution line. |
| 16 | Visitor test and fixes | HITL | 08, 13, 14, 15 | Three first-time visitors and one steward; the top three confusions filed as follow-up tickets. |

## Questions for review

1. Granularity: is 01 (pipeline + minimal ground view) small enough for one sitting, or should the pipeline land first on its own?
2. Blocking edges: 01 starts on a provisional ravine boundary so it is not blocked by 02. OK?
3. Merge or split: fold 09 into 05, 10 into 08, or drop 10?
4. Tracker: local files under `.scratch/globe-v0/issues/`, or GitHub issues in this repo with `ready-for-agent` / `ready-for-human` labels?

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
