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

## FAO's own data (checked 2026-12-19)

- **FRA 2025** (Global Forest Resources Assessment): country reports covering 1990–2025, with a data platform and an API (2026). National statistics, not a map. New "FRA 2025 – Terms and definitions" (2023) supersedes the FRA 2020 document the spec cites; differences to check. Source: https://www.fao.org/forest-resources-assessment/past-assessments/fra-2025/en
- **FAOSTAT Land Use** (bulk CSV, no account: https://bulks-faostat.fao.org/production/Inputs_LandUse_E_All_Data.zip): one value per country per year from 1961, items include Forest land, Primary Forest, Planted Forest, Naturally regenerating forest, Cropland, Permanent crops, Agricultural land. Forest land, 1000 ha, 1990 → 2023: Canada 360,777 → 368,838; Mexico 71,804 → 66,521; Colombia 65,103 → 59,723.
- **FRA 2020 Remote Sensing Survey**: "400 000 FRA remote sensing samples" interpreted by "more than 800 country experts from 126 countries" with JRC; the only FAO product applying the forest land-use definition spatially. Results at global and regional scale; whether sample-level data are published, and sample size, not found yet. Report: https://www.fao.org/3/cb7449en/cb7449en.pdf ; page: https://www.fao.org/forest-resources-assessment/remote-sensing/remote-sensing-survey/en
- **FRA 2010 Remote Sensing Survey**: about 13,500 samples of 10 km × 10 km at each latitude/longitude intersection (~1% of land), Landsat around 1990, 2000, 2005; forest change of 5 ha or more.
- No wall-to-wall FAO forest map was found. GLC-SHARE and FAO's geospatial catalogue could not be read.
