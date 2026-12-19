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
| [#19](https://github.com/yellow-raven/anylifeinthosetrees/issues/19) | Visitor test and fixes | HITL | #9, #10, #11, #15, #16, #17, #18 |

## Proposed additions (awaiting review)

| # | Title | Type | Blocked by | What it delivers |
|---|---|---|---|---|
| 20 | Satellite passes, clouds and precision per site | AFK | #3 | Pipeline queries the Sentinel-2 scene catalogue (Earth Search STAC) for every 2021 pass over each site with its cloud cover; the ground view shows "Sentinel-2 passed over this ravine N times in 2021; X% were cloudy", each layer's resolution and date side by side, and WorldCover's published 76.7% overall accuracy. |
| 21 | Data quality toggle | AFK | #9, #20 | A toggle where fewer clear passes show as sparser dither, so confidence reads as density, not as a new colour. |
| 22 | Satellites in orbit | AFK | #7 | Toggle on the globe: Sentinel-1, Sentinel-2 and the canopy imagery satellites on real orbits (satellite.js, orbital elements fetched at build time), faint ground tracks, swath sweeping a site on a pass; frozen under reduced motion; off by default. |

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
