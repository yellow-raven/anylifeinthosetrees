import numpy as np

from cellstates.rules import block_mean, canopy_cover_share


def test_share_of_1m_cells_at_or_above_5m_per_cell():
    # One 10 x 10 block = one cell; 20 of 100 one-metre pixels reach 5 m.
    heights = np.zeros((10, 10), np.uint8)
    heights.flat[:20] = 20
    heights.flat[20:30] = 4  # just under the height threshold
    share = canopy_cover_share(heights, block_mean(10))
    assert share.shape == (1, 1)
    assert share[0, 0] == 0.2


def test_exactly_5m_counts_as_tall():
    heights = np.full((10, 10), 5, np.uint8)
    assert canopy_cover_share(heights, block_mean(10))[0, 0] == 1.0


def test_meta_mean_height_trap_sparse_tall_trees_still_cover():
    # 20 % of the ground under 20 m crowns, the rest bare: the cell's MEAN height is 4 m,
    # so thresholding Meta's 10 m mean derivative at 5 m would call it treeless.
    # The FAO cover test asks for the share of ground under >= 5 m canopy: 20 %.
    heights = np.zeros((10, 10), np.uint8)
    heights.flat[:20] = 20
    assert heights.mean() == 4.0
    assert canopy_cover_share(heights, block_mean(10))[0, 0] == 0.2


def test_meta_water_is_zero_metres_not_no_data():
    # Meta writes water as 0 m. Treated as no-data, the zeros would drop out and the
    # remaining tall pixels would read as 100 % cover.
    heights = np.zeros((10, 10), np.uint8)
    heights[:, :3] = 15  # a tree-lined bank, the rest is open water at 0 m
    assert canopy_cover_share(heights, block_mean(10))[0, 0] == 0.3


from cellstates.rules import LandUse, fao_forest


def test_cover_must_be_strictly_above_10_percent():
    share = np.array([[0.09, 0.10, 0.11]])
    assert fao_forest(share, LandUse.FOREST).tolist() == [[False, False, True]]


def test_urban_and_agricultural_land_use_exclude_any_cover():
    share = np.array([[0.95]])
    assert not fao_forest(share, LandUse.URBAN)[0, 0]
    assert not fao_forest(share, LandUse.AGRICULTURE)[0, 0]


def test_plantation_counts_as_forest_when_thresholds_are_met():
    # FRA includes Christmas tree plantations in forest.
    assert fao_forest(np.array([[0.5]]), LandUse.PLANTATION)[0, 0]
    assert not fao_forest(np.array([[0.05]]), LandUse.PLANTATION)[0, 0]


def test_exactly_10_percent_from_1m_pixels_is_not_forest():
    heights = np.zeros((10, 10), np.uint8)
    heights.flat[:10] = 12
    share = canopy_cover_share(heights, block_mean(10))
    assert not fao_forest(share, LandUse.FOREST)[0, 0]


from cellstates.rules import State, cell_states

# Four cells: (canopy cover share, WorldCover says trees)
SHARE = np.array([[0.6, 0.6, 0.0, 0.0]])
SAT = np.array([[True, False, True, False]])


def test_states_on_natural_forest_land():
    assert cell_states(SHARE, SAT, LandUse.FOREST).tolist() == [[
        State.AGREE_FOREST, State.FAO_FOREST_SATELLITE_NO_TREES,
        State.SATELLITE_TREES_BELOW_THRESHOLDS, State.AGREE_NOT_FOREST]]


def test_urban_trees_are_erased_by_use_whatever_their_height():
    assert cell_states(SHARE, SAT, LandUse.URBAN).tolist() == [[
        State.ERASED_BY_USE, State.AGREE_NOT_FOREST,
        State.ERASED_BY_USE, State.AGREE_NOT_FOREST]]


def test_agricultural_trees_are_erased_by_use():
    assert cell_states(SHARE, SAT, LandUse.AGRICULTURE)[0, 0] == State.ERASED_BY_USE


def test_plantation_trees_are_counted_by_rule():
    assert cell_states(SHARE, SAT, LandUse.PLANTATION).tolist() == [[
        State.COUNTED_BY_RULE, State.FAO_FOREST_SATELLITE_NO_TREES,
        State.SATELLITE_TREES_BELOW_THRESHOLDS, State.AGREE_NOT_FOREST]]


def test_fill_value_255_is_no_data_not_tall_canopy():
    # A tile edge: half the block is fill (255). The share is over the pixels that have data.
    heights = np.zeros((10, 10), np.uint8)
    heights[:, 5:] = 255
    heights[:, :1] = 12  # 10 of the 50 real pixels are tall
    assert canopy_cover_share(heights, block_mean(10))[0, 0] == 0.2
