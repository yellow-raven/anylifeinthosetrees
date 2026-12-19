# Globe v0: tickets

Source spec: [Any life in those trees? — globe v0 spec](https://claude.ai/artifact/7PTbRVWX8VWgTddzzs8HC2)

Made with Matt Pocock's `to-tickets` skill and published as GitHub issues with native "blocked by" links, labels `ready-for-agent` / `ready-for-human`, milestone "Globe v0" due March 12, 2027. Blocking edges reviewed by an independent subagent; its changes are applied. The issues are the source of truth; this file is a snapshot.

| Issue | Title | Type | Blocked by |
|---|---|---|---|
| [#1](https://github.com/yellow-raven/anylifeinthosetrees/issues/1) | Pipeline: cell states for the Toronto ravine | AFK | None |
| [#2](https://github.com/yellow-raven/anylifeinthosetrees/issues/2) | Choose the three sites and draw their boundaries | HITL | None |
| [#3](https://github.com/yellow-raven/anylifeinthosetrees/issues/3) | First browser slice: Toronto disagreement map | AFK | #1 |
| [#4](https://github.com/yellow-raven/anylifeinthosetrees/issues/4) | "Too small, too thin" cell state | AFK | #3 |
| [#5](https://github.com/yellow-raven/anylifeinthosetrees/issues/5) | Layer toggles and verdict header | AFK | #3 |
| [#6](https://github.com/yellow-raven/anylifeinthosetrees/issues/6) | Prototype: MapLibre globe versus Globe.gl hand-off | HITL | #3 |
| [#7](https://github.com/yellow-raven/anylifeinthosetrees/issues/7) | Orbit view and the dive | AFK | #6 |
| [#8](https://github.com/yellow-raven/anylifeinthosetrees/issues/8) | Prototype: the chosen look on the ravine | HITL | #3 |
| [#9](https://github.com/yellow-raven/anylifeinthosetrees/issues/9) | Slow drift and official visual language | AFK | #4, #5, #8 |
| [#10](https://github.com/yellow-raven/anylifeinthosetrees/issues/10) | All three sites on the globe | AFK | #2, #4, #7 |
| [#11](https://github.com/yellow-raven/anylifeinthosetrees/issues/11) | Hillshade and water basemap | AFK | #3 |
| [#12](https://github.com/yellow-raven/anylifeinthosetrees/issues/12) | Toronto protection outline | AFK | #3 |
| [#13](https://github.com/yellow-raven/anylifeinthosetrees/issues/13) | Field capture and handmade textures | HITL | #2 |
| [#14](https://github.com/yellow-raven/anylifeinthosetrees/issues/14) | Ground drawer with placeholder material | AFK | #3 |
| [#15](https://github.com/yellow-raven/anylifeinthosetrees/issues/15) | Real ground material and audio fades | AFK | #7, #13, #14 |
| [#16](https://github.com/yellow-raven/anylifeinthosetrees/issues/16) | Phone layout | AFK | #5, #7, #14 |
| [#17](https://github.com/yellow-raven/anylifeinthosetrees/issues/17) | Intro text | HITL | #7 |
| [#18](https://github.com/yellow-raven/anylifeinthosetrees/issues/18) | Public link | HITL | #3 |
| [#19](https://github.com/yellow-raven/anylifeinthosetrees/issues/19) | Visitor test and fixes | HITL | #9, #10, #11, #15, #16, #17, #18, #20, #21, #22 |
| [#20](https://github.com/yellow-raven/anylifeinthosetrees/issues/20) | Satellite passes, clouds and precision per site | AFK | #3 |
| [#21](https://github.com/yellow-raven/anylifeinthosetrees/issues/21) | Data quality toggle | AFK | #9, #20 |
| [#22](https://github.com/yellow-raven/anylifeinthosetrees/issues/22) | Satellites in orbit | AFK | #7 |

## Draft tickets (awaiting review)

| # | Title | Type | Version | Blocked by | What it delivers |
|---|---|---|---|---|---|
| 23 | Other maps of the same cells | AFK | v0 | #5 | Pipeline pulls Hansen v1.11, GLAD 2020, Esri/Impact Observatory 2021, WorldCover 2020, NTEMS (Ontario sites) and JRC TMF (coffee site, if in range); reads each with its own definition of forest or trees; writes a yes/no per map per cell and a count to the summary JSON. The verdict header lists each map's answer and year. Licences confirmed (NTEMS still open); JRC GFC2020 and IDEAM checked and added if no account is needed. |
| 24 | "How many maps call this forest" layer | AFK | v0 | #9, #23 | A toggle where the agreement count ("4 of 7 maps say forest") is drawn as dither density, like data quality; WorldCover 2020 versus 2021 shown as the algorithm-change case with ESA's own statement. |
| 25 | Time slider per site | AFK | v0 or v1 | #23 | A slider from 1984 or 2000 to 2024 stepping through the years each map covers: Hansen loss year, Esri yearly, WorldCover 2020/2021, NTEMS for Ontario. Header and agreement count follow the chosen year. |
| 26 | Canopy height side by side, with uncertainty | AFK | v1 | #5 | Meta v1, Meta v2 and ETH 2020 heights per cell in the header, with ETH's per-pixel standard deviation; GEDI lidar footprints as dots where a laser measured the trees. ETH no-account access to the SD layer and GEDI login confirmed first. |
| 27 | The verdict as a range | AFK | v0 (reported errors), v1 (per-pixel uncertainty) | #4 | Each measurement becomes a range (canopy height ± its error; later per-pixel SD and the spread across maps). The pipeline runs the FAO rules many times with plausible values (spatially correlated errors, not independent pixel noise) and gives each cell a probability of counting as FAO forest, and each site a forest area range ("FAO forest here: between X and Y ha, depending on measurement error"). Cells that flip between runs are drawn as their own state. Error figures taken from the papers. |

If 23–25 are v0, the visitor test (#19) also waits on them. v1 tickets go in a separate "Globe v1" milestone.

## Idea under discussion: zooming in breaks the single definition (global)

From orbit, one definition and one confident answer. Zooming in anywhere, that answer splits into what each map says: "forest in 1 of 7 maps", "0 of 7 but canopy 18 m", "canopy but no forest". Zooming out averages the disagreement away, which is how a single official number is made.

- Globe-scale definition: FAO's numeric thresholds (over 10% cover of vegetation taller than 5 m) applied to Hansen tree cover 2000, labelled "FAO thresholds, without land use". Land use cannot be mapped globally.
- Global maps available for the count: WorldCover 2020 and 2021, Esri/Impact Observatory, Hansen, GLAD, ETH canopy height, Meta canopy height v1/v2, JRC GFC2020 (to check). Regional only: JRC TMF (tropics), NTEMS (Canada).
- Architecture: still static. A global tile pyramid in one PMTiles file down to roughly 100–300 m, plus full detail at the three sites. Computing it is a one-off offline job, most practical in Earth Engine (free account for the build, not for visitors).
- Proposed: a prototype on one 100 × 100 km region (Southern Ontario) to test legibility and cost before committing to the whole globe.

Ontario lidar elevation: v1, no ticket.

## Look decision (from the shader lab)

Chosen settings in [Globe shader knobs](https://claude.ai/artifact/Ab2V7q4SsUXu8DjsyeLjqv), preset "Chosen look":

```json
{"cell":260,"hz":0.05,"desync":0.6,"warp":1.2,"soft":0.97,"glitch":0,"rgb":0.004,"dither":0.75,"grain":0.3,"warm":0,"glow":0.07,"rot":0.01}
```

What it means for the tickets:
- Fine, heavily warped, soft-edged cells on the globe: organic shapes, not a visible 10 m grid (#7).
- Decided: soft on the globe, hard pixels in the ground view. The ground view blends from soft to hard 10 m pixels as the visitor zooms in, so the accounting grid shows only up close (#8, #9).
- Flicker at 0.05 Hz (one switch every 20 s), not the spec's 1–2 Hz: disagreement reads as slow drift. Spec change (#9).
- No glitch tear; only a faint colour split, strong dither and heavy grain carry the "glitch" (#8, #9).
- Cold palette, almost no atmosphere, near-still rotation (#7).

## Lessons from the Southern Ontario zoom prototype (proposed, not yet applied to the issues)

Prototype: [Zoom prototype: Southern Ontario](https://claude.ai/artifact/M4vvNa8FR4Zvn7ycpG29H9), code in `prototypes/zoom-ontario/`. Tested only in a software renderer so far.

### Architecture
1. **One WebGL2 fragment shader draws globe and ground in one continuous zoom.** No MapLibre or Globe.gl hand-off was needed, and float precision held down to 30 m. This answers most of #6; what is left is a performance check on real phones and GPUs.
2. **Site data as textures, not tiles.** Per site: one bitmask texture (which maps call each cell forest, plus land use and water) and per-map 0/255 textures whose GPU mipmaps give "% forest in any square" at any zoom. Site files: ~4 MB bitmask + ~4.4 MB fractions for 100 × 100 km at 40 m. Static hosting still holds; the PMTiles pyramid is not needed for v0.
3. **Shader for the look, CPU for the truth.** Hover figures are counted exactly from the same data in JavaScript; the shader uses mipmap approximations. Keep that split.
4. **Global context without Earth Engine is feasible for four maps.** WorldCover 2020/2021, Esri 2021 and Meta CHM v2 read from their overviews onto a 0.1° grid in ~3 min (sampled percentages; Meta threshold on averaged heights). Hansen and GLAD have no overviews: global needs Earth Engine or ~1 TB.
5. **Gotchas to put in the pipeline ticket:** Natural Earth leaves France and Norway as -99 (use ISO_N3_EH); "no FAO figure" must be its own state; decode PNGs with colour conversion off; GLAD GLCLU tree classes are 25–48 and 125–148 (3 m to >25 m); Meta's 10 m derivative is mean height (v1 was p95) and water is 0 m, not no-data.
6. **Grid:** the prototype used one 40 m web-mercator grid for all maps. The spec says 10 m cells. Decide per site whether 10 m (WorldCover, Esri, Meta native) or 30 m (Hansen, GLAD native) is the unit visitors read.

### Design
7. **Warp the texture, never the geography.** A screen-sized warp made the ground slide on every zoom. Organic shapes must come from noise fixed to the ground, blended over several octaves so detail grows in instead of morphing.
8. **0.05 Hz is still too much flicker when thousands of cells disagree.** Use a slow sine fade, damp it near the ground, keep grain static.
9. **Soft everywhere; hard pixels only where the visitor asks.** Revises "soft on the globe, hard in the ground view": the ground stays organic and only the square under the cursor (or a lens; undecided) turns into hard pixels. Pixels should be big (25–50 px) and halve per zoom step.
10. **No panels, boxes, legends or narrated stages.** Exact figures appear only beside the cursor. This conflicts with the verdict header (#5), the intro text (#17) and possibly the drawer (#14).
11. **Honesty rules:** moss must equal the measured fraction (no visual lift); places with no figure look different from places with low forest; FAO country shares only at the farthest zoom, measured data takes over within the first zoom step.
12. **Zoom stays anchored under the cursor; no automatic drift** towards a site. Sites are reached by a link or by searching.
13. **Colour meanings that worked:** moss (forest), dark (not), ochre speckle (maps disagree), salmon (canopy the land-cover maps or FAO land use do not count), hollow grey (no figure).
14. **Touch has no hover**: reading needs tap-and-hold or a fixed reticle on phones (#16).

### Plan and content
15. **The prototype drifted from the brief**: it shows maps disagreeing with each other, not FAO's definition disagreeing with them. The FAO verdict per cell (#1, #4, draft #27) stays the centre; map-vs-map agreement (#23, #24) is context and comes after.
16. **The ravines must be the landing place, with a number:** hectares inside the ravine protection area that meet FAO's tree thresholds but are excluded as urban. Move #12 earlier and give it that figure.
17. **The clearcut half of the headline needs a boreal site** with Hansen loss drawn as "still forest according to FAO" (temporarily unstocked). Make sure #2 picks one.
18. **The EUDR's own map (JRC GFC2020)** is not loaded and its access is unchecked.

### Proposed ticket changes
| Issue | Change |
|---|---|
| #1 Pipeline | Output textures (bitmask + per-map fractions) and a summary JSON; add Hansen loss year; gotchas from lesson 5; decide 10 m vs 30 m. |
| #3 First browser slice | Single WebGL2 shader instead of MapLibre; hover readout instead of panels. |
| #5 Layer toggles and verdict header | Rewrite as "Hover readout": figures beside the cursor, no header box; toggles reduced to keys or dots, if any. |
| #6 MapLibre vs Globe.gl | Close as answered by the prototype, or narrow to "Renderer check on real phones and GPUs". |
| #7 Orbit view and dive | One continuous zoom anchored under the cursor; FAO country shares from afar dissolving within the first step; warp in the texture only. |
| #8 Chosen look on the ravine | Mostly done; narrow to the hover choice (one square, lens, figures only), HITL. |
| #9 Slow drift | Slow fade damped near the ground, static grain, honesty rules (lesson 11). |
| #12 Toronto protection outline | Move earlier (block only on #1); add the ravine figure (lesson 16). |
| #16 Phone layout | Add reading on touch (lesson 14). |
| #17 Intro text | Re-think given "no panels"; possibly a single line that fades. |
| #2 Choose sites | Require a boreal clearcut site. |
| Draft #23 Other maps | Reuse `build.py`; six maps already fetched for Southern Ontario. |
| Draft #24 Agreement layer | Becomes the ochre speckle state, not a toggle. |
| New | Global context grid (four maps, 0.1°), from `global.py`. |
| New | Check and load JRC GFC2020 (EUDR reference map). |
| New | Clearcut state: Hansen loss inside FAO forest drawn as "still forest". |
