# cellstates: per-cell FAO verdicts for globe v0

Takes a site boundary and a hand-set land-use label. Pulls the public layers for that area and computes the FAO forest verdict for every 10 m cell. Sets that verdict against what the satellite map says, and writes the result as textures for the shader renderer plus a summary JSON.

## Run

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[test]'
.venv/bin/cellstates build sites/toronto-ravine.geojson --land-use urban
.venv/bin/pytest
```

The command writes into `out/<site id>/`. It needs network access but no accounts. Downloads are clipped to the site and cached in `.cache/`, so a second run fetches nothing. Delete `.cache/` to fetch again.

`--land-use` is one of `forest`, `plantation`, `urban` or `agriculture`. It is set by hand per site, because no satellite can see land use. Following the spec: city land is `urban`, a coffee farm is `agriculture`, and a Christmas tree farm is `plantation`.

`sites/toronto-ravine.geojson` is a **provisional** boundary: a 1 km square around Glen Stewart Ravine. Issue #2 draws the real one.

## Sources

| Layer | Source | Read as |
|---|---|---|
| Canopy height | Meta and WRI Canopy Height Maps v2, 1 m tiles (`dinov3_global_chm_v2_ml3`) | Share of 1 m pixels at 5 m or taller in each cell |
| Canopy imagery date | Meta CHM v2 metadata polygons | Dates listed in the summary |
| Satellite land cover | ESA WorldCover 2021 (v200) | Class 10 "Tree cover" = trees; class 80 = water |
| Tree cover 2000, loss year | Hansen / UMD Global Forest Change v1.11 | Nearest 30 m pixel; loss year 1–23 = 2001–2023 |

The tile URLs are worked out from the boundary (`src/cellstates/sources.py`), and the summary records every URL it read.

Attribution: © ESA WorldCover project / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. Canopy Height Maps v2 by WRI and Meta (CC BY 4.0). Hansen/UMD/Google/USGS/NASA (CC BY 4.0).

## The rules (`src/cellstates/rules.py`)

These follow the [globe v0 spec](https://claude.ai/artifact/7PTbRVWX8VWgTddzzs8HC2), which uses the FRA 2025 definition (word for word the same as FRA 2020).

- **Height and cover:** take the share of a cell's 1 m canopy pixels at 5 m or taller. The cell passes if that share is above 10 %, and exactly 10 % fails.
- **Land use:** on `urban` or `agriculture` land, no cell is FAO forest. On `forest` or `plantation` land, a cell is forest if it passes height and cover.
- **Area and width:** 0.5 ha and 20 m. Not applied yet; that is the "Too small, too thin" ticket.

Cell states (the R channel of `cells.png`):

| Code | State | FAO | WorldCover |
|---|---|---|---|
| 0 | Outside the site | | |
| 1 | Agree: forest | forest | trees |
| 2 | Agree: not forest | not forest | no trees |
| 3 | Erased by use | not forest (urban or agricultural land) | trees |
| 4 | Counted by rule | forest (plantation) | trees |
| 5 | FAO forest, satellite no trees | forest | no trees |
| 6 | Satellite trees, under FAO height or cover | not forest (not by use) | trees |

States 5 and 6 are not in the spec's table. They cover the two cases the table leaves out on forest or plantation land, where the canopy map and WorldCover disagree. They can't occur on urban or agricultural land. How they look on screen is up to the renderer tickets.

### Data traps handled (tested in `tests/test_rules.py`)

- **Meta's 10 m derivative gives a mean height**, while v1 gave the 95th percentile. Take a cell where 20 % of the ground is under 20 m crowns: its mean height is 4 m, so thresholding the mean at 5 m would call it treeless. The pipeline reads the 1 m tiles and measures cover directly.
- **Meta writes water and bare ground as 0 m, not no-data.** Every 1 m pixel counts towards the share. If the zeros were dropped as no-data, a tree-lined bank would read as 100 % cover.
- **255 is the fill value, not a height.** Fill pixels are left out of the share, as the prototype did for the 10 m tiles. A cell with no canopy data at all stops the build instead of reading as 255 m trees.

The build runs these same rule functions (`canopy_cover_share`, `meets_tree_thresholds`, `fao_forest`, `cell_states`). Only the step that averages 1 m pixels into cells is swapped: the tests use a block mean, the build an average reprojection onto the 10 m grid.

## Grid unit: 10 m

Visitors read 10 m cells. The reasons:

- **The spec counts in 10 m cells.** The FAO verdict is "computed per 10 m cell", and 0.5 ha is 50 cells, which the "too small, too thin" rule will rely on.
- **Two of the three inputs are native at 10 m or finer.** WorldCover is 10 m, and the canopy map is 1 m (about 135 one-metre pixels per cell). Hansen is the only 30 m input.
- **The sites are small and narrow.** The ravine site is about 1 km across: 100 cells at 10 m, 33 at 30 m. The 20 m width rule needs at least two cells to tell a strip under 20 m from one over it, which 30 m cells cannot do.
- **Cost is tiny.** A 1 km site at 10 m is about 10,000 cells, so textures stay a few kilobytes.

**What it costs:** Hansen's 30 m pixels (about 20 × 28 m at Toronto's latitude) are copied into each 10 m cell they cover. The tree-cover-2000 and loss-year layers therefore show blocky 2–3 cell patches, and their areas carry 30 m precision, not 10 m.

The grid sits in the site's UTM zone (EPSG:32617 for Toronto), snapped to 10 m, so a cell is 0.01 ha. `summary.json` gives the CRS, the affine transform and the lon/lat corners for placing the textures on the globe. Hectares are cell counts × 0.01, with UTM scale error under 0.1 %.

## Outputs (`out/<site id>/`)

| File | Contents |
|---|---|
| `cells.png` | RGBA, one pixel per cell. **R** state code (table above). **G** flags: bit 0 FAO forest, 1 WorldCover trees, 2 canopy ≥ 5 m over > 10 %, 3 water, 4 inside the boundary, 5 Hansen tree cover 2000 ≥ 10 %, bits 6–7 land use (0 forest, 1 plantation, 2 urban, 3 agriculture). **B** Hansen loss year (0 none, 1–23 = 2001–2023), kept for the clearcut state. **A** always 255. |
| `layer-*.png` | One 8-bit greyscale texture per layer, 0 or 255 per cell: `inside`, `fao-forest`, `satellite-trees`, `canopy-5m-over-10pct`, `land-use-excluded`, `water`, `hansen-cover-2000`, `hansen-loss`. Cells outside the boundary are 0. The GPU's mipmaps then give "% of this square" at any zoom; divide by the `inside` mip for the share of the site. |
| `summary.json` | Grid placement. Hectares per state. Tree cells (WorldCover trees inside the boundary, water excluded) with the share and hectares **erased** and **counted** (Agree: forest + Counted by rule). Hectares meeting FAO's tree thresholds and how many of those are excluded by use. Hansen loss by year. Canopy imagery dates. Every source URL read. |
| `worldcover-class.png` | 8-bit greyscale: the WorldCover 2021 class code per cell (10 tree cover, 20 shrubland, 30 grassland, 40 cropland, 50 built-up, 60 bare, 70 snow and ice, 80 water, 90 herbaceous wetland, 95 mangroves, 100 moss and lichen), 0 outside the boundary. |
| `quicklook.png` | The cell states at 4× with a legend, for checking by eye. |

**Decoding the textures:** every PNG is lossless and carries no colour profile (no `iCCP`, `sRGB`, `gAMA` or `cHRM` chunk). The bytes are data, not colours, so decode them with colour conversion off. In WebGL, set `UNPACK_COLORSPACE_CONVERSION_WEBGL` to `NONE` and `UNPACK_PREMULTIPLY_ALPHA_WEBGL` to `false`; with `createImageBitmap`, pass `colorSpaceConversion: "none"` and `premultiplyAlpha: "none"`. Sample `cells.png` with `NEAREST` filtering, because its channels are codes and bits, not intensities.

## First numbers: Toronto ravine (provisional boundary, land use `urban`)

The square covers 99.96 ha, all land. Of that:
- **WorldCover trees:** 55.93 ha, and all of it is erased by use.
- **Canopy that meets FAO's tree thresholds** (5 m, over 10 % cover): 70.2 ha, all excluded because the land is urban.
- **Hansen loss:** 0.39 ha, all in 2017.
- **Canopy imagery:** dated 2018-07-10.
