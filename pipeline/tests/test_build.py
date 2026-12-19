import json

import numpy as np
import pytest
from PIL import Image
from rasterio.warp import transform

from cellstates.build import build_site
from cellstates.sources import Sources
from cellstates.rules import LandUse, State

# A synthetic site near the Toronto ravine: a 200 m square, west half under 20 m canopy,
# east half bare; WorldCover calls the whole area trees; Hansen loss in 2017 in the north.
LON, LAT = -79.293, 43.679
WEST, SOUTH, EAST, NORTH = LON - 0.0025, LAT - 0.0018, LON + 0.0025, LAT + 0.0018


def site_geojson(tmp_path):
    ring = [[WEST, SOUTH], [EAST, SOUTH], [EAST, NORTH], [WEST, NORTH], [WEST, SOUTH]]
    path = tmp_path / "site.geojson"
    path.write_text(json.dumps({"type": "Feature", "properties": {"id": "test-site", "name": "Test site"},
                                "geometry": {"type": "Polygon", "coordinates": [ring]}}))
    return path


@pytest.fixture
def sources(write_geotiff):
    # Canopy: Web Mercator, ~1.19 m, covering 600 m around the site.
    (cx,), (cy,) = transform("EPSG:4326", "EPSG:3857", [LON], [LAT])
    res = 1.1943285669558463
    n = 700
    chm = np.zeros((n, n), np.uint8)
    chm[:, : n // 2] = 20
    left, top = cx - n // 2 * res, cy + n // 2 * res
    # WorldCover: lon/lat, 1/12000 degree, all tree cover (class 10).
    wres = 1 / 12000
    wc = np.full((120, 120), 10, np.uint8)
    # Hansen: lon/lat, 1/4000 degree; tree cover 2000 = 60 %; loss in 2017 in the north half.
    hres = 1 / 4000
    tc = np.full((40, 40), 60, np.uint8)
    loss = np.zeros((40, 40), np.uint8)
    loss[:20] = 17
    return Sources(
        chm_1m=[write_geotiff("chm.tif", chm, crs="EPSG:3857", left=left, top=top, res=res)],
        worldcover=[write_geotiff("wc.tif", wc, crs="EPSG:4326", left=LON - 60 * wres, top=LAT + 60 * wres, res=wres, nodata=0)],
        hansen_treecover2000=[write_geotiff("tc.tif", tc, crs="EPSG:4326", left=LON - 20 * hres, top=LAT + 20 * hres, res=hres)],
        hansen_lossyear=[write_geotiff("loss.tif", loss, crs="EPSG:4326", left=LON - 20 * hres, top=LAT + 20 * hres, res=hres)],
    )


def read_summary(out):
    return json.loads((out / "test-site" / "summary.json").read_text())


def test_urban_site_erases_every_tree_cell(tmp_path, sources):
    out = tmp_path / "out"
    build_site(site_geojson(tmp_path), LandUse.URBAN, out, sources, tmp_path / "cache")
    s = read_summary(out)
    assert s["land_use"] == "urban"
    assert s["grid"]["cell_m"] == 10
    # About 400 m x 400 m: 16 ha.
    assert 13 < s["inside"]["ha"] < 19
    assert s["trees"]["erased"]["share"] == 1.0
    assert s["trees"]["erased"]["ha"] == s["trees"]["satellite_trees"]["ha"]
    assert s["trees"]["counted"]["ha"] == 0
    # West half meets FAO's height and cover thresholds, and is excluded by use.
    assert s["trees"]["meets_fao_tree_thresholds"]["ha"] == pytest.approx(s["inside"]["ha"] / 2, rel=0.1)


def test_plantation_site_counts_tall_trees_by_rule(tmp_path, sources):
    out = tmp_path / "out"
    build_site(site_geojson(tmp_path), LandUse.PLANTATION, out, sources, tmp_path / "cache")
    s = read_summary(out)
    assert s["trees"]["erased"]["ha"] == 0
    assert s["trees"]["counted"]["share"] == pytest.approx(0.5, abs=0.05)
    states = s["states"]
    assert states["Counted by rule"]["ha"] + states["Satellite trees, under FAO height or cover"]["ha"] == s["inside"]["ha"]


def test_cell_texture_packs_state_flags_and_loss_year(tmp_path, sources):
    out = tmp_path / "out"
    build_site(site_geojson(tmp_path), LandUse.URBAN, out, sources, tmp_path / "cache")
    cells = np.array(Image.open(out / "test-site" / "cells.png"))
    r, g, b, a = (cells[..., i] for i in range(4))
    inside = (g & 0b10000) > 0
    assert set(np.unique(r[inside])) == {State.ERASED_BY_USE}
    assert (r[~inside] == State.OUTSIDE).all()
    assert ((g[inside] >> 6) == 2).all()  # land use code 2 = urban
    north, south = b[: b.shape[0] // 3][inside[: b.shape[0] // 3]], b[-b.shape[0] // 3:][inside[-b.shape[0] // 3:]]
    assert (north == 17).all() and (south == 0).all()  # Hansen loss year 2017 kept as 17
    assert (a == 255).all()


def test_textures_are_lossless_pngs_without_colour_profile(tmp_path, sources):
    out = tmp_path / "out"
    build_site(site_geojson(tmp_path), LandUse.URBAN, out, sources, tmp_path / "cache")
    site = out / "test-site"
    expected = {"cells.png", "quicklook.png", "summary.json"} | {
        "worldcover-class.png"} | {
        f"layer-{n}.png" for n in ["inside", "fao-forest", "satellite-trees", "canopy-5m-over-10pct",
                                   "land-use-excluded", "water", "hansen-cover-2000", "hansen-loss"]}
    assert {p.name for p in site.iterdir()} == expected
    for png in site.glob("*.png"):
        data = png.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        for chunk in (b"iCCP", b"sRGB", b"gAMA", b"cHRM"):
            assert chunk not in data, f"{png.name} carries {chunk!r}"
    layer = np.array(Image.open(site / "layer-satellite-trees.png"))
    assert set(np.unique(layer)) <= {0, 255}


def test_summary_lists_the_canopy_imagery_dates_over_the_site(tmp_path, sources):
    # Meta's metadata tiles: polygons of acquisition dates. One covers the site, one is far away.
    def square(w, s, e, n):
        return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}
    meta = tmp_path / "meta.geojson"
    meta.write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"acq_date": "2018-07-10"}, "geometry": square(LON - 0.01, LAT - 0.01, LON + 0.01, LAT + 0.01)},
        {"type": "Feature", "properties": {"acq_date": "2020-04-02"}, "geometry": square(LON + 1, LAT + 1, LON + 2, LAT + 2)},
    ]}))
    sources.chm_metadata = [str(meta)]
    out = tmp_path / "out"
    build_site(site_geojson(tmp_path), LandUse.URBAN, out, sources, tmp_path / "cache")
    assert read_summary(out)["canopy_imagery_dates"] == ["2018-07-10"]


def test_canopy_fill_value_is_no_data_in_the_build(tmp_path, sources, write_geotiff):
    # A canopy tile that is all fill (255) over the site has no data there: the build must
    # refuse, not read 255 as 255 m trees.
    (cx,), (cy,) = transform("EPSG:4326", "EPSG:3857", [LON], [LAT])
    res = 1.1943285669558463
    fill = np.full((700, 700), 255, np.uint8)
    sources.chm_1m = [write_geotiff("fill.tif", fill, crs="EPSG:3857", left=cx - 350 * res, top=cy + 350 * res, res=res)]
    with pytest.raises(ValueError, match="canopy height does not cover"):
        build_site(site_geojson(tmp_path), LandUse.URBAN, tmp_path / "out", sources, tmp_path / "cache")


def test_worldcover_class_texture_keeps_the_satellite_land_cover(tmp_path, sources):
    out = tmp_path / "out"
    build_site(site_geojson(tmp_path), LandUse.URBAN, out, sources, tmp_path / "cache")
    site = out / "test-site"
    cls = np.array(Image.open(site / "worldcover-class.png"))
    inside = np.array(Image.open(site / "layer-inside.png")) == 255
    assert set(np.unique(cls[inside])) == {10}
    assert (cls[~inside] == 0).all()


def test_summary_records_every_source_read(tmp_path, sources):
    out = tmp_path / "out"
    build_site(site_geojson(tmp_path), LandUse.URBAN, out, sources, tmp_path / "cache")
    assert set(read_summary(out)["sources"]) == {"chm_1m", "chm_metadata", "worldcover", "hansen_treecover2000", "hansen_lossyear"}
