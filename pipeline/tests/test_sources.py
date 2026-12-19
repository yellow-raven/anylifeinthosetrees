from cellstates.sources import public_sources

RAVINE = (-79.2992, 43.6745, -79.2868, 43.6835)  # west, south, east, north


def test_toronto_ravine_resolves_to_the_tiles_seen_on_the_public_buckets():
    s = public_sources(RAVINE)
    assert s.worldcover == [
        "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N42W081_Map.tif"]
    assert s.hansen_lossyear == [
        "https://storage.googleapis.com/earthenginepartners-hansen/GFC-2023-v1.11/Hansen_GFC-2023-v1.11_lossyear_50N_080W.tif"]
    assert s.hansen_treecover2000 == [
        "https://storage.googleapis.com/earthenginepartners-hansen/GFC-2023-v1.11/Hansen_GFC-2023-v1.11_treecover2000_50N_080W.tif"]
    assert s.chm_1m == [
        "https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/0302231312.tif"]
    assert s.chm_metadata == [
        "https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/metadata/0302231312.geojson"]


def test_bounds_across_tile_edges_list_every_tile():
    # Straddles WorldCover's 45 N row and Hansen's 80 W column.
    s = public_sources((-80.01, 44.99, -79.99, 45.01))
    assert [u.rsplit("_", 2)[-2] for u in s.worldcover] == ["N42W081", "N45W081"]
    assert [u.rsplit("_", 2)[-2] + "_" + u.rsplit("_", 2)[-1][:4] for u in s.hansen_lossyear] == ["50N_090W", "50N_080W"]


def test_canopy_tiles_across_a_quadkey_edge_match_metas_tile_index():
    # Expected keys looked up in Meta's tiles.geojson for this box.
    s = public_sources((-80.17, 44.0, -80.15, 44.01))
    assert sorted(u.rsplit("/", 1)[-1] for u in s.chm_1m) == ["0302231211.tif", "0302231300.tif"]
