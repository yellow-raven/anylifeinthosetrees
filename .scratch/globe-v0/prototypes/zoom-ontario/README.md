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
