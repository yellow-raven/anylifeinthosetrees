# Globe v0: tickets

Source spec: [Any life in those trees? — globe v0 spec](https://claude.ai/artifact/7PTbRVWX8VWgTddzzs8HC2)

Made with Matt Pocock's `to-tickets` skill and published as GitHub issues with native "blocked by" links, labels `ready-for-agent` / `ready-for-human`, milestone "Globe v0" due March 12, 2027. Blocking edges reviewed by an independent subagent; its changes are applied. The issues are the source of truth; this file is a snapshot.

| Issue | Title | Type | Blocked by |
|---|---|---|---|
| [#1](https://github.com/yellow-raven/anylifeinthosetrees/issues/1) | Pipeline: cell states for the Toronto ravine | AFK | None |
| [#2](https://github.com/yellow-raven/anylifeinthosetrees/issues/2) | Choose the sites and draw their boundaries (adds a boreal clearcut, data only) | HITL | None |
| [#3](https://github.com/yellow-raven/anylifeinthosetrees/issues/3) | First browser slice: Toronto disagreement map | AFK | #1 |
| [#4](https://github.com/yellow-raven/anylifeinthosetrees/issues/4) | "Too small, too thin" cell state | AFK | #3 |
| [#5](https://github.com/yellow-raven/anylifeinthosetrees/issues/5) | Hover readout | AFK | #3 |
| [#6](https://github.com/yellow-raven/anylifeinthosetrees/issues/6) | Renderer check on real phones and GPUs | HITL | None |
| [#7](https://github.com/yellow-raven/anylifeinthosetrees/issues/7) | Orbit view and the dive | AFK | #6 |
| [#8](https://github.com/yellow-raven/anylifeinthosetrees/issues/8) | Prototype: hover choice on the ravine | HITL | #3 |
| [#9](https://github.com/yellow-raven/anylifeinthosetrees/issues/9) | Slow drift and honest visual language | AFK | #4, #5, #8 |
| [#10](https://github.com/yellow-raven/anylifeinthosetrees/issues/10) | All three sites on the globe | AFK | #2, #4, #7 |
| [#11](https://github.com/yellow-raven/anylifeinthosetrees/issues/11) | Hillshade and water basemap | AFK | #3 |
| [#12](https://github.com/yellow-raven/anylifeinthosetrees/issues/12) | Toronto ravine outline and figure | AFK | #1 |
| [#13](https://github.com/yellow-raven/anylifeinthosetrees/issues/13) | Field capture and handmade textures | HITL | #2 |
| [#14](https://github.com/yellow-raven/anylifeinthosetrees/issues/14) | Ground drawer with placeholder material | AFK | #3 |
| [#15](https://github.com/yellow-raven/anylifeinthosetrees/issues/15) | Real ground material and audio fades | AFK | #7, #13, #14 |
| [#16](https://github.com/yellow-raven/anylifeinthosetrees/issues/16) | Phone layout | AFK | #5, #7, #14 |
| [#17](https://github.com/yellow-raven/anylifeinthosetrees/issues/17) | Intro text | HITL | #7 |
| [#18](https://github.com/yellow-raven/anylifeinthosetrees/issues/18) | Public link | HITL | #3 |
| [#19](https://github.com/yellow-raven/anylifeinthosetrees/issues/19) | Visitor test and fixes | HITL | #9, #10, #11, #15, #16, #17, #18, #20, #21, #22, #25, #28, #29, #31 |
| [#20](https://github.com/yellow-raven/anylifeinthosetrees/issues/20) | Satellite passes, clouds and precision per site | AFK | #3 |
| [#21](https://github.com/yellow-raven/anylifeinthosetrees/issues/21) | Data quality toggle | AFK | #9, #20 |
| [#22](https://github.com/yellow-raven/anylifeinthosetrees/issues/22) | Satellites in orbit | AFK | #7 |
| [#24](https://github.com/yellow-raven/anylifeinthosetrees/issues/24) | Other maps of the same cells | AFK | #5 |
| [#25](https://github.com/yellow-raven/anylifeinthosetrees/issues/25) | Disagreement between maps as unsettled ground | AFK | #9, #24 |
| [#26](https://github.com/yellow-raven/anylifeinthosetrees/issues/26) | Time slider per site (version undecided, no milestone) | AFK | #24 |
| [#27](https://github.com/yellow-raven/anylifeinthosetrees/issues/27) | Canopy height side by side, with uncertainty (Globe v1) | AFK | #5 |
| [#28](https://github.com/yellow-raven/anylifeinthosetrees/issues/28) | The verdict as a range | AFK | #4 |
| [#29](https://github.com/yellow-raven/anylifeinthosetrees/issues/29) | Global context grid | AFK | #7 |
| [#30](https://github.com/yellow-raven/anylifeinthosetrees/issues/30) | EUDR reference map (JRC GFC2020) | AFK | #1 |
| [#31](https://github.com/yellow-raven/anylifeinthosetrees/issues/31) | Clearcut state: still forest according to FAO | AFK | #2, #3 |

## Draft tickets (published)

Drafts 23–27 were published as #24–#28 (#23 is the pull request that installed the skills). #26 has no milestone until its version is decided; #27 is in the "Globe v1" milestone. #29–#31 came from the prototype lessons below.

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

## Lessons from the Southern Ontario zoom prototype (applied to the issues)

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
15. **The prototype drifted from the brief**: it shows maps disagreeing with each other, not FAO's definition disagreeing with them. The FAO verdict per cell (#1, #4, #28) stays the centre; map-vs-map agreement (#24, #25) is context and comes after.
16. **The ravines must be the landing place, with a number:** hectares inside the ravine protection area that meet FAO's tree thresholds but are excluded as urban. Move #12 earlier and give it that figure.
17. **The clearcut half of the headline needs a boreal site** with Hansen loss drawn as "still forest according to FAO" (temporarily unstocked). Make sure #2 picks one.
18. **The EUDR's own map (JRC GFC2020)** is not loaded and its access is unchecked.

### Ticket changes applied

| Issue | Change |
|---|---|
| #1 | Outputs textures (bitmask + per-map fractions) and a summary JSON; Hansen loss year; gotchas from lesson 5; 10 m vs 30 m decision. |
| #2 | Adds a boreal clearcut site, data only. |
| #3 | Single WebGL2 shader, no legend box, a Sources link, WebGL2 fallback. |
| #5 | Now "Hover readout": figures beside the cursor; verdict header and toggles dropped. |
| #6 | Narrowed to "Renderer check on real phones and GPUs"; no longer blocked. |
| #7 | One continuous zoom anchored under the cursor; FAO country shares only at the farthest zoom; warp in the texture only. |
| #8 | Narrowed to the hover choice (one square, lens, figures only). |
| #9 | Slow fade damped near the ground, static grain, honesty rules. |
| #12 | Now "Toronto ravine outline and figure"; blocked only by #1. |
| #16 | Reading on touch. |
| #17 | One fading line, or none. |
| #24 | Reuses `build.py`; six maps already fetched for Southern Ontario. |
| #25 | The ochre speckle state, not a toggle. |
| #29 | Global context grid (four maps, 0.1°) from `global.py`. |
| #30 | Check and load JRC GFC2020. |
| #31 | Hansen loss inside FAO forest drawn as "still forest". |
