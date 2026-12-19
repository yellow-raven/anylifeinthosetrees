# THROWAWAY PROTOTYPE: zoom from countries to disagreeing pixels (Southern Ontario)

Question: does "one definition from orbit, six disagreeing maps up close" read, if the
farthest zoom shows countries and the borders dissolve as you zoom in?

Live page: https://claude.ai/artifact/M4vvNa8FR4Zvn7ycpG29H9 (variants via the three dots, keys 1-3, or `?variant=breath|sediment|fault`).

Version 3 (current): the shader-knobs globe look at every zoom (warped moss, salmon and ochre flecks, grain); each spot shows moss in proportion to its forest fraction, whose source sharpens with zoom (FAO country share → Hansen ~1 km → six maps at 30 m). Exact figures only on hover. Version 2 (dark, narrated stages, variant dots) and version 1 (MapLibre with panels) are in git history.
Version 1 (MapLibre, panels, boxes) is in git history; dropped because it lost the feeling of the globe.

Run locally:

    python3 build.py          # ~2 min; fetches only the box from public COGs, no accounts
    python3 global.py         # ~4 min; four maps worldwide on a 0.1 degree grid from their overviews
    python3 world.py          # world texture: FAO forest share per country, land, country ids
    python3 -m http.server -d site 8765

Box: 80.0–78.8 W, 43.3–44.3 N (Toronto, Oak Ridges Moraine, farmland). Grid: 40 m web mercator (~29 m on the ground).

Zoom stages: countries shaded by FAOSTAT 2020 forest share (borders fade z2.5–4.5, fills fade by z6.5)
→ one definition (FAO >10 % on Hansen 2000 tree cover, ~1 km, soft) z4–9.8 → 30 m hard pixels from z8.5.

First numbers (land only): share called forest per map: Hansen 31 %, GLAD 19 %, WorldCover 2021 36 %,
WorldCover 2020 37 %, Esri 24 %, Meta CHM v2 (FAO thresholds) 24 %. 56 % of cells no map calls forest,
15 % all six do, 29 % are disputed.

Shortcuts taken: land use is WorldCover built-up/cropland share in 1 km (>50 %), not a land-use map;
Meta CHM v2 read from Meta's 10 m mean derivative, not the 1 m source; GLAD trees ≥5 m includes wetland trees.

Version 4: organic surface everywhere driven by four global maps (WorldCover 2020/2021, Esri 2021, Meta CHM v2) on a 0.1° grid;
FAO country shares only at the farthest zoom; hard squares only inside a lens around the cursor; zoom anchored under the cursor.

Version 5: near the ground in the box, colour follows FAO's verdict (our reading of it), not map agreement:
moss = FAO forest with trees; salmon = trees FAO does not count (mostly built-up or farmed land within 500 m,
or a patch under 0.5 ha); blue = FAO forest with no trees (Hansen saw ≥10 % cover in 2000 and loss in 2001–2021,
no map sees trees now, land not city or farm: FAO's "temporarily unstocked"); ochre speckle = some map sees trees.
In the box: 149,708 ha FAO forest with trees, 7,039 ha trees on urban land, 9,488 ha on farmland, 9,507 ha in
patches under 0.5 ha, 994 ha FAO forest without trees, 1,059 ha young trees 3–5 m (GLAD). "Toronto ravines" fly link
to the Don Valley. Files added: fracC.png (mipmapped verdict fractions), verdict.png (hover: state, loss year, young).

Version 5.1: urban land is now GHSL Degree of Urbanisation 2020 (urban centres and clusters, classes 21–30, 1 km,
CC BY 4.0) or mostly built-up within 500 m. FAO counts trees in urban parks and gardens as "other land with tree cover"
(FRA 2020/2025 notes; FAO's Remote Sensing Survey: "Settlement with trees includes urban green areas, parks and
gardens"), so High Park and the Toronto ravines are no longer FAO forest; Rouge Park (GHSL very low density rural) is.
Box now: 130,280 ha FAO forest with trees, 30,408 ha trees on urban land, 768 ha FAO forest without trees.
Needs .cache/ghsl/GHS_SMOD_E2020_GLOBE_R2023A_54009_1000_V2_0.tif (JRC GHSL FTP, ~36 MB zip).
