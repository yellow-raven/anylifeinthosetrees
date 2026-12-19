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
