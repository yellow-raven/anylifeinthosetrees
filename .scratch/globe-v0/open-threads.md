# Open threads (as of 2026-12-19)

## Decisions needed
1. Scope for v0 (six weeks part-time): which of the additions ship in v0 and which wait for v1.
2. Globe: what drives the soft look from orbit. One world map (A), coarse global disagreement (B), relief only (C), or the global zoom-unravelling idea (prototype first).
3. Country borders at the farthest zoom only, as FAO's per-country answer, then dissolving on zoom.
4. Versions for draft tickets: #25 time slider (v0 or v1), #26 canopy side by side (v1), #27 verdict as a range (v0 with reported errors?).

## Work agreed or offered, not done
5. Publish draft tickets #23–#27 to GitHub (after 1 and 4).
6. Architecture: spec suggestions (per-site data files drawn by one shader in a custom MapLibre layer; dataset registry; global tile pyramid if the zoom idea goes ahead; update the architecture diagram), reword #1, #3, #5, #9, draft #28 dataset registry.
7. Caveats display: draft a ticket (caveat card per map in the verdict header; "can't see here" outline; "outside validated range" grain).
8. Caveat findings into the spec:
   - "Satellite: tree cover" means at least 10% tree cover with no height rule; WorldCover over-reports trees (~80% user's accuracy; "overestimate trees particularly in temperate regions").
   - WorldCover 2020 vs 2021 "cannot be compared to identify changes" (stronger than the current suggestion says).
   - Copernicus DEM is a surface model: the hillshade shows tree tops, not the ravine floor.
   - Hansen: not for area estimates from pixel counts; pre-2011 years not reprocessed.
   - Each map's own definition shown beside its answer.
9. Global zoom idea: draft the Southern Ontario prototype ticket; spec suggestion replacing "no global coverage".
10. Land-use sources: verify the candidate list (licence, access, Christmas tree / coffee / urban classes) before spec or tickets.

## Gaps in the reading
11. Not read: GEDI (Dubayah 2020), Hansen 2013, NTEMS (Hermosilla 2022), JRC GFC2020 (EUDR), Colombia IDEAM. PDFs dropped in the repo would let us read them. [S] items from summaries need checking.
