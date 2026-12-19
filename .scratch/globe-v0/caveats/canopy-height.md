# Caveats: canopy height

Read 2026-12-19. [S] = from a model summary of the part of the paper not read verbatim; check before publishing. Relevance lines are our inference, not the authors'.

## Meta/WRI Canopy Height Maps v1 — Tolan et al. 2024 (arXiv 2304.07213v3 HTML, partial)
- What: heights matched to GEDI RH95 [S]; "tree" labels = over 1 m tall, crown over 3 m; canopy extent thresholded at 5 m [S].
- Dates: Maxar ~0.6 m, 2017–2020, mixed dates per area (e.g. California 90% within 2018–2020) [S].
- Accuracy: MAE 2.8 m, mean error 0.6 m (abstract). NEON MAE 2.7 m, RMSE 4.5 m, R² 0.69; São Paulo MAE 5.1 m, R² 0.41 [S]. Regional GEDI R² from 0.12 (N. Africa) to 0.73 (N. America) [S].
- Varies with: saturation above 30 m [S]; overestimates trees ≤15 m by ~1.1 m, underestimates >15 m by ~1.0 m [S]; terrain slope changes shadow length and so predicted height [S].
- Uncertainty: none per pixel.
- Failure modes: georegistration errors [S]; edges; field validation only under 25 m [S].
- Authors on agroforestry: intercropped agroforestry is "difficult due to the presence of multiple species, multiple canopy strata, and trees of different ages".
- Relevance: ravine slopes (shadow effect); short Christmas trees below validated range; shade coffee flagged as hard.

## Meta/WRI Canopy Height Maps v2 — Brandt, Yi, Tolan et al. 2026 (arXiv 2603.06382v1 HTML, partial)
- What: ~1.2 m pixels, values in integer metres; no minimum tree height defined [S].
- Dates: Maxar Vivid2, ~80% of images 2018–2020; single date per area; a companion raster gives acquisition year [S]. Not attributable to one year of interest [S].
- Accuracy [S]: MAE 3.0 m, R² 0.86, bias 0.0 (own test set; v1 on same set MAE 4.3 m). Against GEDI MAE 3.1 m, RMSE 6.4 m, R² 0.70, "higher uncertainty in sparsely treed landscapes". Against ICESat-2 MAE 2.9 m.
- Varies with [S]: tall crowns still underestimated; low sun (<45°, e.g. winter above 40°N) R² 0.42 vs 0.6; ~10% of images cloud-affected; ~20% off-nadir >25° ("over-generalization and displacement of tree footprints"); leafless deciduous trees and long shadows.
- Geolocation: Maxar mean 8.7 m [S].
- Uncertainty: none per pixel.
- Failure modes [S]: seamlines between acquisitions, haze, terrain shadow; water mistaken for snowy forest (fixed with zero-height samples).
- Use [S]: compare under similar season and light; mask water, built-up and bare ground for statistics.
- Relevance: Toronto winter imagery (leaf-off, low sun); integer metres blur 2–3 m Christmas tree rows; coffee structure named as a use case but not validated.

## ETH Global Canopy Height 2020 — Lang et al. (arXiv 2204.08322v1 preprint, not the 2023 Nature version)
- What: canopy top height = GEDI RH98; water and non-vegetated set to 0 m [S].
- Dates: Sentinel-2 May–Sept 2020; GEDI training 2019–2020.
- Accuracy: RMSE 6.0 m, bias 1.3 m (held-out GEDI); balanced RMSE 7.3 m. Error grows with height. Overestimates ~2.5 m in tropical conifers, mangroves, tundra.
- Effective resolution coarser than 10 m: "each map pixel effectively indicates the largest canopy top height within a GEDI footprint" (~25 m); canopy gaps not preserved.
- Uncertainty: per-pixel mean and variance (ensemble). Dropping the 20% most uncertain cut RMSE 6.0 → 5.2 m. Calibration worse for SD <4 m; recalibrate per application.
- Failure modes: tile-border offsets at high northern latitudes; extrapolated north of 51.6° (no GEDI).
- Relevance: narrow ravine below effective resolution; Christmas tree rows and coffee under-storey not resolvable.

## NASA GEDI — Dubayah et al. 2020
- Not read (publisher blocked). No caveats recorded yet.
