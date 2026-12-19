# Candidate datasets: uncertainty, history, disagreement

Checked against the source pages on 2026-12-19. "Unchecked" = page could not be read or did not say.

## Canopy height: per-pixel uncertainty

| Dataset | Years | Resolution | Per-pixel uncertainty | Access | Licence |
|---|---|---|---|---|---|
| Meta/WRI Canopy Height Maps v1 | imagery 2009–2020, 80% from 2018–2020 | ~1 m | None. Global MAE 2.8 m (Meta blog); files carry an observation date (per file or per pixel unchecked) | AWS, no account | CC BY 4.0 |
| Meta/WRI Canopy Height Maps v2 | unchecked (Vantor imagery) | ~1 m | None found; paper (arXiv 2603.06382) abstract gives no figures | AWS, no account | CC BY 4.0 |
| ETH Global Canopy Height (Lang et al.) | 2020 (Sentinel-2, GEDI 2019–2020) | 10 m | Yes: per-pixel standard deviation (aleatoric + epistemic) | ETH Research Collection, Earth Engine, Esri; SD layer confirmed as an Earth Engine asset, in the no-account download unchecked | CC BY 4.0 |
| GLAD forest height | 2000 and 2020 | 30 m | No; heights for two dates, gain/loss | glad.umd.edu, no account | CC BY |
| NASA GEDI (lidar on the ISS) | Dec 2018 → 2025, gap Mar 2023–Apr 2024 | ~25 m footprints, not a map | Per-shot quality flags (unchecked) | NASA Earthdata (login likely, unchecked) | Open |

## Forest and land cover through time

| Dataset | Years | Resolution | What it says | Access | Licence |
|---|---|---|---|---|---|
| Hansen / UMD Global Forest Change v1.11 | 2000–2023 | 30 m | Tree cover % in 2000 (vegetation over 5 m), loss year 2001–2023, gain 2000–2012 | Google Cloud tiles, no account | CC BY 4.0 |
| GLAD Land Cover and Land Use Change | 2000, 2020 | 30 m | Forest extent and height, change type (stable, loss, gain, degraded) | no account | CC BY |
| Impact Observatory / Esri LULC | 2017–2024, yearly | 10 m | 9 classes incl. Trees, Crops, Rangeland | AWS, no account | CC BY 4.0 |
| ESA WorldCover | 2020 (v100), 2021 (v200) | 10 m | 11 classes; 74.4% and 76.7% accuracy; the two years use different algorithms, so some "change" is the algorithm | AWS / Zenodo, no account | CC BY 4.0 |
| Dynamic World | 2015 → now | 10 m | 9 classes with per-pixel probabilities | Earth Engine account | CC BY 4.0 |
| ESA CCI Land Cover | page says 1992–2015 (later years on Copernicus Climate Data Store, unchecked) | 300 m | land-cover classes | name/email form | unchecked |
| Canada NTEMS (Hermosilla, White, Wulder) | 1984–2022 | 30 m | annual land cover, treed area, harvest and wildfire year | opendata.nfis.org, no account | unchecked |
| JRC Tropical Moist Forest | 1990–2025 | 30 m | undisturbed / degraded forest, deforestation and regrowth year | no account | free, no restriction (Copernicus) |
| JRC Global Forest Cover 2020 (EUDR reference) | 2020 | unchecked | forest / not forest for EUDR | unchecked (page needs JavaScript) | unchecked |
| Colombia IDEAM SMByC | unchecked | unchecked | national forest / non-forest and deforestation | unchecked (server down) | unchecked |

## Land use (candidates, from memory, not yet checked against sources)

Land use is mostly not visible from space: it comes from zoning, cadastres, agricultural surveys and mapping communities, so it is local, uneven, and disagrees too.

| Dataset | Scope | What it says about use | Notes to check |
|---|---|---|---|
| GHSL Degree of Urbanisation (JRC) | Global, ~1 km; built-up surface ~10 m | Urban centre / urban cluster / rural | Proxy for "predominantly urban"; open licence to confirm |
| OpenStreetMap landuse tags | Global, uneven | landuse=residential/farmland/orchard/forest, leisure=park; landuse=forest (use) vs natural=wood (cover) | ODbL (share-alike on derived databases) |
| GLAD cropland 2000–2019; ESA WorldCereal 2021 | Global, 30 m / 10 m | Cropland (annual crops) | Tree crops and agroforestry largely missed |
| MapSPAM (IFPRI) | Global, ~10 km | Crop areas by crop, incl. arabica and robusta coffee | Statistics allocated to pixels, coarse |
| WRI Spatial Database of Planted Trees | Many countries | Plantation and tree-crop polygons with species | Coverage of Canada, Mexico, Colombia to check |
| City of Toronto zoning and Official Plan land use | Toronto | Legal land-use designation | Open Government Licence – Toronto |
| Ontario SOLRIS | Southern Ontario | Land use incl. plantations | Christmas tree farms as a class to check |
| AAFC Annual Crop Inventory | Canada, 30 m | Crop type per year | Christmas trees / nursery class to check |
| INEGI Uso de suelo y vegetación (Serie VII) | Mexico, 1:250,000 | Land use and vegetation incl. agriculture | Coffee as a class to check |
| Corine Land Cover Colombia (IDEAM) | Colombia, 1:100,000 | Includes permanent crops, coffee reportedly a class | To check |
| WDPA protected areas | Global | Protection status | Licence restricts redistribution |
