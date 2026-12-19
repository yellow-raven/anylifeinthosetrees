"""The forest rules, as pure functions on arrays.

FAO forest (FRA 2020 and FRA 2025, identical wording): land over 0.5 ha with trees
higher than 5 m and canopy cover over 10 %, not predominantly under agricultural or
urban land use. The area and width test (0.5 ha, 20 m) is a later ticket.
"""
from typing import Callable

import numpy as np

TALL_M = 5          # FAO height threshold, metres
COVER_SHARE = 0.10  # FAO canopy cover threshold, strictly above
CHM_FILL = 255      # canopy-height fill value (no data); 0 m is real ground or water


def block_mean(block: int) -> Callable[[np.ndarray], np.ndarray]:
    """Average aligned block x block squares: the cell value for pixels that nest exactly."""
    def to_cells(a: np.ndarray) -> np.ndarray:
        h, w = a.shape[0] // block, a.shape[1] // block
        return np.nanmean(a[:h * block, :w * block].reshape(h, block, w, block), axis=(1, 3))
    return to_cells


def canopy_cover_share(heights_1m: np.ndarray, to_cells: Callable[[np.ndarray], np.ndarray]) -> np.ndarray:
    """Share of each cell's ground under canopy of at least 5 m, from 1 m canopy heights.

    Every 1 m pixel with data counts, including 0 m (Meta writes water and bare ground as
    0 m, not no-data); fill pixels (255) are NaN and left out. Never feed this a 10 m
    mean-height product: a mean blends height and cover. `to_cells` averages the 0/1/NaN
    mask onto the cell grid, ignoring NaN (a block mean, or a reprojection with average
    resampling).
    """
    tall = np.where(heights_1m == CHM_FILL, np.nan, heights_1m >= TALL_M).astype(np.float32)
    return to_cells(tall)


def meets_tree_thresholds(cover_share: np.ndarray) -> np.ndarray:
    """Height and cover test: canopy of at least 5 m over more than 10 % of the cell."""
    return cover_share > COVER_SHARE


class LandUse:
    """Hand-set land-use label per site (no satellite can see land use)."""
    FOREST = "forest"            # land used as forest, not a plantation
    PLANTATION = "plantation"    # forest plantation, e.g. Christmas trees (FRA: forest)
    URBAN = "urban"              # FRA: excluded
    AGRICULTURE = "agriculture"  # FRA: excluded, incl. agroforestry with crops under trees
    ALL = (FOREST, PLANTATION, URBAN, AGRICULTURE)
    EXCLUDED = (URBAN, AGRICULTURE)


def fao_forest(cover_share: np.ndarray, land_use: str) -> np.ndarray:
    """FAO verdict per cell from the height and cover share and the site's land use."""
    if land_use not in LandUse.ALL:
        raise ValueError(f"unknown land use {land_use!r}; one of {LandUse.ALL}")
    meets = meets_tree_thresholds(cover_share)
    if land_use in LandUse.EXCLUDED:
        return np.zeros_like(meets)
    return meets


class State:
    """Cell state codes, as written into the cell texture (0 = outside the site)."""
    OUTSIDE = 0
    AGREE_FOREST = 1                      # FAO forest, satellite trees
    AGREE_NOT_FOREST = 2                  # FAO not forest, satellite no trees
    ERASED_BY_USE = 3                     # satellite trees on urban or agricultural land
    COUNTED_BY_RULE = 4                   # FAO forest by plantation rule, satellite trees
    FAO_FOREST_SATELLITE_NO_TREES = 5     # canopy meets FAO thresholds, WorldCover says no trees
    SATELLITE_TREES_BELOW_THRESHOLDS = 6  # WorldCover trees, canopy under FAO height or cover
    NAMES = {
        OUTSIDE: "Outside the site",
        AGREE_FOREST: "Agree: forest",
        AGREE_NOT_FOREST: "Agree: not forest",
        ERASED_BY_USE: "Erased by use",
        COUNTED_BY_RULE: "Counted by rule",
        FAO_FOREST_SATELLITE_NO_TREES: "FAO forest, satellite no trees",
        SATELLITE_TREES_BELOW_THRESHOLDS: "Satellite trees, under FAO height or cover",
    }


def cell_states(cover_share: np.ndarray, satellite_trees: np.ndarray, land_use: str) -> np.ndarray:
    """State per cell: the FAO verdict set against the satellite's answer."""
    fao = fao_forest(cover_share, land_use)
    sat = satellite_trees.astype(bool)
    out = np.full(fao.shape, State.AGREE_NOT_FOREST, np.uint8)
    if land_use in LandUse.EXCLUDED:
        out[sat] = State.ERASED_BY_USE
        return out
    out[fao & sat] = State.COUNTED_BY_RULE if land_use == LandUse.PLANTATION else State.AGREE_FOREST
    out[fao & ~sat] = State.FAO_FOREST_SATELLITE_NO_TREES
    out[~fao & sat] = State.SATELLITE_TREES_BELOW_THRESHOLDS
    return out
