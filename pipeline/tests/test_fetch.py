import os

import numpy as np

from cellstates.fetch import fetch_window


def test_second_fetch_reads_the_cache_not_the_source(tmp_path, write_geotiff):
    arr = np.arange(100, dtype=np.uint8).reshape(10, 10)
    src = write_geotiff("src.tif", arr, crs="EPSG:4326", left=-80.0, top=44.0, res=0.01)
    bounds = (-79.97, 43.93, -79.93, 43.97)  # west, south, east, north
    cache = tmp_path / "cache"

    first = fetch_window(src, bounds, cache)
    os.remove(src)
    second = fetch_window(src, bounds, cache)

    assert first.array.shape == (4, 4)
    assert first.array[0, 0] == 33  # row 3, column 3 of the source
    np.testing.assert_array_equal(first.array, second.array)
    assert second.transform == first.transform
    assert str(second.crs) == "EPSG:4326"
