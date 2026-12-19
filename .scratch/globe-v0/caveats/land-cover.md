# Caveats: land cover

Read in full: ESA WorldCover 2021 v200 Product User Manual (PUM v2.0, 2022-10-24) and Product Validation Report (PVR v2.0, 2022-10-25); Brown et al. 2022, Dynamic World, Sci Data (PMC full text); Planetary Computer STAC description of Impact Observatory/Esri io-lulc-annual-v02 (short description only).

## ESA WorldCover 2021 v200 (10 m, annual)

**Tree class definition**
- Class 10 "Tree cover": "any geographic area dominated by trees with a cover of 10% or more" (PUM Table 3, p.15).
- Understorey can be anything: "built-up, permanent water bodies, … can be present below the canopy, even with a density higher than trees" (PUM p.15).
- Tree height threshold: not stated. Shrubs are defined as "less than 5 m tall" without a main stem (class 20, p.15); a 5 m tree cut-off is not stated.
- Minimum mapping unit: not stated (pixel-based classification; validation uses 10 m SSUs).
- Plantations: "Areas planted with trees for afforestation purposes and plantations (e.g. oil palm, olive trees) are included in this class" (p.15).
- Orchards / woody crops: "perennial woody crops will be classified as the appropriate tree cover or shrub land cover type" (Cropland, p.15).
- Urban trees: not stated directly; Built-up says "Urban green (parks, sport facilities) is not included in this class" (p.15).
- Agroforestry: not stated. Swamp forests are tree cover; mangroves are a separate class 95.

**Inputs, dates, clouds, quality layer**
- Sentinel-2 L2A + Sentinel-1 GRD (gamma0), 1 Jan to 31 Dec 2021 (PUM §3.4.3); max one observation per day per tile (p.9).
- Clouds/shadows/cirrus removed with the L2A SCL; 10-day median composites (20-day window); gaps linearly interpolated (p.9).
- 115 features: 64 S2, 12 S1, 2 DEM (Copernicus 30 m), 23 positional (lat/lon, Ecoregions2017 biome/realm), 14 TerraClimate (p.9). CatBoost.
- Expert rules use OSM, Global Mangrove Watch, GHSL, WSF 2019 and WorldCover 2020, "not imprinted in the final land cover map" (p.9).
- InputQuality layer (§3.3.2, p.16): Band 1 = number of S1 observations; Band 2 = number of S2 L2A observations; Band 3 = % (0-100) of invalid S2 observations discarded after cloud/shadow filtering. Band 2 + Band 3 give valid S2 count.
- InputQuality is ~60 m (1/2000°), not 10 m (p.16); downloadable "only from options 1 or 2" (Terrascope viewer / Python), not AWS/Zenodo/GEE (p.23).

**Accuracy (PVR §3.1, Tables 2, 3, A2.x; 95% CI)**
- Global overall 76.7 ± 0.5% (2,162,366 SSUs, 21,624 PSUs). v100 (2020) was 74.4%.
- Tree cover global: user's 80.0 ± 0.7%, producer's 91.9 ± 0.5%. "a slight overestimation of trees was observed" (PVR p.15).
- North America: overall 74.6 ± 1.2%; tree UA 80.6 ± 2.0, PA 91.6 ± 1.4 (Table A2.6).
- South America: overall 77.9 ± 1.1%; tree UA 85.2 ± 1.4, PA 94.9 ± 0.8 (Table A2.7).
- Other continents tree UA/PA: Africa 80.3/80.1, Europe 79.1/94.9, Eurasia 76.6/97.0, Asia 81.3/93.4, Oceania 64.1/87.6.
- Commission > omission for trees in most continents "except Africa" (PVR p.16).
- Main tree confusions (global, % area mapped as tree but reference other): grassland 3.1, shrubland 2.4, cropland 0.4. In N. America: grassland 2.8, shrubland 2.2.
- Region notes: Oceania "trees vs grassland confusions in the open woodlands of Australia"; Eurasia shrub/grass vs trees "in Siberian temperate tundra" (p.16).
- Biome-level accuracy: not stated. Mexico validation is under "North America" (PVR Annex 1).
- Reference labels are 2015-2019 visual interpretation of VHR imagery, updated for 2021 by revisiting 4,410 sites (PVR §2.1.2).
- Lenient scoring: each SSU has a primary label and an "alternative" label = 3x3 neighbourhood mode; "Both the labels are compared with the mapped label" (PVR p.14).
- VHR geolocation errors "can have an impact on the obtained accuracy numbers" (PVR p.13).

**Known errors and artefacts**
- "cloud artefacts might still appear in areas with persistent cloud cover" despite S1 (PUM §4, p.17).
- "Hard borders": S2 orbit/block borders visible where classes are confused, due to differing observation counts (p.17).
- Water misclassified on glacier ablation zones and mountain shadows; irrigated agriculture vs herbaceous wetland (pp.17-18).
- "tended to overestimate trees particularly in temperate regions such as Eurasia and Europe" (PVR §4, p.21); tundra mapped as trees.
- Sharp cropland/grassland divides (Nigeria) and landscape-mismatched artefacts (Russia/Mongolia) (PVR Fig. 9).

**Year/version comparability**
- 2020 = v100, 2021 = v200: "most changes between both maps are due to changes in the used algorithms" (PUM §2.2, p.10).
- "v100 for 2020 and v200 for 2021 cannot be compared to identify changes in land cover" (PVR p.19).

**Should not be used for**
- Change detection between 2020 and 2021 (above).
- Analysis via WMS/WMTS: "not suitable for analysis as the data are represented only as RGB images" (PUM §5.3.1.4).
- Other explicit prohibitions: not stated.

**Relevance (our inference)**
- (a) Toronto ravines: a 10% cover threshold should capture ravine canopy as Tree cover; parks are not Built-up but their class is not stated. N. America tree UA ~81% means ~1 in 5 mapped tree pixels is not tree in reference. Narrow ravine edges are vulnerable to 10 m geolocation and the lenient neighbourhood scoring.
- (b) Christmas tree plantation: plantations and perennial woody crops go to "tree cover or shrub", so young, short stock may land in Shrubland (shrub < 5 m) and mature blocks in Tree cover; harvest rotation is invisible in a single year and not comparable 2020 vs 2021.
- (c) Shade coffee (Mexico/Colombia): with ≥10% shade-tree cover and understorey allowed "even with a density higher than trees", it would be Tree cover, indistinguishable from forest. Persistent tropical cloud raises artefact risk; check InputQuality Band 3. Mexico scored under N. America (UA 80.6), Colombia under S. America (UA 85.2).

## Dynamic World V1 (Brown et al. 2022; 10 m, per-image NRT)

**Tree class definition**
- Trees: "Any significant clustering of dense vegetation, typically with a closed or dense canopy"; "Taller and darker than surrounding vegetation" (Table 1).
- Includes "Dense green shrubs", "Plantations such as apples, bananas, citrus, and rubber", swamp, and "Any burned areas of the above" (Table 1).
- No height or percent-cover threshold: "Unlike single-pixel labels, which are usually defined in terms of percent cover thresholds", labels are dense polygons (Methods).
- Annotation minimum mapping unit "50 × 50 m (5 × 5 pixels)" (Training dataset collection). Model output is per 10 m pixel.
- Urban: Built area includes "A mixture of residential buildings, streets, lawns, trees" and houses with "small patches of trees" (Table 1).
- Parks, golf courses, lawns and "Tree cut-throughs for power lines" are Grass (Table 1).
- Agroforestry: not stated.

**Inputs, dates, clouds, quality**
- Sentinel-2 L1C TOA, 2015-06-27 to present; one prediction per S2 image (Data Records). Bands B1, B8A, B9, B10 dropped; all upsampled to 10 m.
- Scenes with CLOUDY_PIXEL_PERCENTAGE > 35% skipped, so output is at "about half" S2 revisit (2-5 days) frequency.
- Cloud mask: S2 Cloud Probability at 65% ∩ Cloud Displacement Index ∩ cirrus threshold; shadows by projecting the cloud mask 5 km away from the sun; final mask resampled to 100 m.
- Output bands: 9 class probabilities (sum to 1) + "label" (Top-1) (Table 2). No per-pixel observation-count band; users composite themselves.
- Training images are from 2019 only; ~4,000 expert + ~20,000 non-expert tiles.

**Accuracy (409 test tiles, 10 per biome per hemisphere)**
- Primary metric, Expert Consensus: overall agreement 73.8%; Trees UA 70.2%, PA 93.2% (Table 7).
- Three Expert Strict: overall 88.4%; Trees UA 87.5%, PA 97.5% (Table 6).
- Non-expert vs expert consensus agreement 77.8%; non-expert Trees UA 81.5%, PA 87.3% (Table 5).
- Main tree confusions (Consensus, pixels mapped Trees): crops 2.57 M, shrub & scrub 2.53 M, grass 1.02 M, flooded vegetation 0.80 M (of ~25.0 M).
- By continent / North or Latin America: not stated. By biome: "most strongly in temperate and tree-dominated biomes"; arid shrubland vs crops worst (Uncertainties).
- Same-date comparison vs other products: CGLS 66.3%, ESA CCI 61.6%, NLCD 66.7%, LCMAP 75.0% (Table 10, cross-walked).

**Known errors and artefacts**
- "missed clouds are typically misclassified as Snow & Ice and missed shadows as Water" (Uncertainties).
- Deciduous forest pixel labelled Snow & Ice when snow-covered and higher Shrub & Scrub "before leaf-out" (Fig. 9, Massachusetts).
- Arid shrubland: crop vs shrub probabilities "tends towards 0.5" (Fig. 10, Texas).
- "performance varies spatially and temporally as a function of both the quality of S2 cloud masking and variability in land cover".

**Year/version comparability**
- Each image tagged with dynamicworld_algorithm_version and qa_algorithm_version (Table 3); whether past imagery is reprocessed on a version change: not stated.
- L1C chosen because it "is not subject to a change in processing algorithm in the future". Pre-2017 or later-year consistency testing: not stated.

**Should not be used for**
- Area/population estimates from the paper's matrices: "not population confusion matrices and thus cannot be used to estimate population parameters".
- No official annual map: "we intentionally do not provide a standard derivative map product"; users must validate their own composites.
- Label band may not fit all needs; users may threshold probabilities to their own definitions (Usage Notes).

**Relevance (our inference)**
- (a) Toronto ravines: residential streets with trees can be Built area by definition; a 50 m annotation MMU may under-train narrow ravine strips. Winter images will show snow or shrub over deciduous canopy, so use leaf-on composites. Tree probability band is a natural "range" rather than yes/no.
- (b) Christmas tree plantation: conifers stay green, so seasonality helps, but young short stock is not "taller and darker" and may read as Shrub & Scrub or Crops (the two largest tree confusions). Harvest makes pixels flip in the per-image series.
- (c) Shade coffee: tree plantations (citrus, banana, rubber) are Trees; coffee not named. Expect Trees if the shade canopy is dense. Clouds over tropical highlands mean far fewer valid images; check how many images feed any composite.

## Impact Observatory / Esri 10 m Annual LULC V2 (io-lulc-annual-v02)

- Source: Planetary Computer STAC description only; the paper was not read. Most items below are "not stated".
- Tree class: value 2 "Trees"; definition, height/cover thresholds and MMU not stated. Plantations, orchards, agroforestry and urban trees not stated.
- Other classes: Water, Flooded vegetation, Crops, Built area, Bare ground, Snow/ice, Clouds (value 10), Rangeland; 0 = No Data.
- Inputs: Sentinel-2, 10 m, 2017-2023 (STAC interval 2017-01-01 to 2024-01-01). Each year is "a composite of LULC predictions for 9 classes throughout the year".
- Training: "billions of human-labeled pixels (curated by the National Geographic Society)"; deep learning model.
- Cloud handling: a "Clouds" class exists in the legend; method not stated. Observation counts / quality layer: not stated.
- Accuracy: "an assessed average accuracy of over 75%". Tree class UA/PA, region and biome figures: not stated.
- Known errors: v02 reduces "anomalous change between classes, particularly between “Bare” and any of the vegetative classes". The amount left is not stated.
- Comparability: improved over previous release (io-lulc-9-class); realigned to the ESA S2 UTM tiling grid. v1 vs v2 should not be mixed (our inference).
- Should not be used for: not stated.
- Relevance (our inference): (a)/(b)/(c) cannot be judged without a class definition. A single annual "Trees" label hides seasonal and harvest dynamics. Pixels labelled Clouds (10) mark where the year's imagery never cleared, which is useful for our cloud-coverage visibility layer.

## Cross-source notes (our inference)
- The three "tree" classes are not the same thing: WorldCover is ≥10% cover, pixel-based, plantations included. DW is dense/closed canopy, taller and darker, polygon-trained, per image. IO is undefined in what we read. Disagreement maps between them partly reflect definitions, not errors.
- None states a tree height threshold, so none maps directly onto FAO forest (5 m, 10%, 0.5 ha). WorldCover's 10% cover matches FAO's cover criterion only.
- Only WorldCover ships per-pixel observation counts (~60 m). DW ships per-pixel class probabilities. IO ships neither (as far as stated).
