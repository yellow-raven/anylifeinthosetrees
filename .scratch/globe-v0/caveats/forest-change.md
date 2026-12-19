# Caveats: forest cover and change

Read 2026-12-19. [S] = from a model summary of unread parts. Hansen 2013 and Hermosilla 2022 papers were blocked by publishers; their dataset pages were read instead.

## Hansen / UMD Global Forest Change v1.11 (dataset page)
- treecover2000 = "canopy closure for all vegetation taller than 5m", 0–100% per 30 m cell; the user chooses the threshold.
- Loss = "stand-replacement disturbance, or a change from a forest to non-forest state", 2001–2023. Gain 2000–2012 only. Measures canopy loss, not land use.
- Inconsistent over time: sensor change, Landsat 7 scan-line gaps from 2002, algorithm change; years before 2011 not reprocessed. "should be performed with caution"; use a 3-year moving average for trends.
- Short-cycle plantation clearing and smallholder rotation "may be differentially mapped" across periods.
- Not for: "definitive area estimation should not be made using pixels counts". A "relative indicator of spatiotemporal trends".
- No accuracy on the page; "a full validation ... incorporating Landsat 8 has not been undertaken."
- Attribution: "Source: Hansen/UMD/Google/USGS/NASA."
- Relevance (inferred): Christmas tree harvests likely show as loss; shade coffee falls either side of whatever cover threshold we pick.

## GLAD Land Cover and Land Use Change 2000–2020 (Potapov et al. 2022)
- Forest = "tree canopy height ≥5 m, including natural and planted trees"; no cover criterion. Includes agroforestry and orchards; differs from FAO by including trees outside forests and excluding temporarily unstocked areas.
- Accuracy: forest extent 2020 overall 97.2%, user's 94.6%, producer's 94.8% [S]; loss producer's 58.7% (conservative; ~41% of loss missed); gain producer's 57.8% [S]. Height vs GEDI RMSE 6.75 m, MAE 4.76 m [S]; saturates above 30 m [S].
- Single trees and narrow features "usually omitted" [S]; persistent cloud lowers accuracy [S].
- Not for: "findings from the land cover map overlays should be confirmed with reference sample data"; map areas not adequate for national reporting without a sample [S].
- Relevance (inferred): Christmas trees under 5 m are not forest here (the opposite of FAO); shade coffee counts as forest if the shade canopy reaches 5 m (also the opposite of FAO).

## JRC Tropical Moist Forest (Vancutsem et al. 2021, PMC copy)
- Humid tropics only; closed forests; 0.09 ha pixels; single trees not captured [S].
- Disturbance accuracy 91.4%; disturbance area underestimated 11.8%.
- Deforestation = conversion "visible more than 2.5 years"; shorter = degradation. Coffee is not in the plantation class [S].
- "undisturbed" is not "primary"; baseline may include old secondary forest.
- Relevance: only the coffee site, if it lies in humid tropical forest; shade coffee may show as degraded or closed forest (inferred).

## Canada NTEMS (NFIS catalogue; paper not read)
- Annual land cover 1984–2022; change limited to stand-replacing harvest and fire; harvest vs fire hard to attribute for some events.
- NTEMS also publishes an FAO Forest 2022 layer: "The FAO definition incorporates land use, whereby trees removed by fire and harvesting for instance, remain forest".
- Structure layers "not designed for operational forest management."
- No forest definition, accuracy or licence on the page; Ontario urban and farm areas likely outside the forested-ecosystem mapping (inferred).
