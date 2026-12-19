import pytest
import rasterio
from rasterio.transform import from_origin


@pytest.fixture
def write_geotiff(tmp_path):
    """Write a small single-band GeoTIFF and return its path."""
    def write(name, array, *, crs, left, top, res, nodata=None):
        path = tmp_path / name
        with rasterio.open(path, "w", driver="GTiff", width=array.shape[1], height=array.shape[0],
                           count=1, dtype=array.dtype, crs=crs, nodata=nodata,
                           transform=from_origin(left, top, res, res)) as dst:
            dst.write(array, 1)
        return str(path)
    return write
