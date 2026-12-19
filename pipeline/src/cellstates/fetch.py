"""Read the part of a remote raster that covers a site, with an on-disk cache."""
import hashlib
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rasterio
from rasterio.errors import WindowError
from rasterio.warp import transform_bounds
from rasterio.windows import Window


@dataclass
class Clip:
    array: np.ndarray  # empty when the source does not reach the bounds
    transform: rasterio.Affine | None
    crs: rasterio.crs.CRS | None
    nodata: float | None


def _is_remote(url: str) -> bool:
    return url.startswith(("http://", "https://"))


def _cache_path(cache_dir, url: str, key: str, suffix: str) -> Path:
    digest = hashlib.sha256(f"{url}|{key}".encode()).hexdigest()[:16]
    return Path(cache_dir) / f"{Path(url).stem}-{digest}{suffix}"


def _write_atomically(path: Path, write) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    write(tmp)
    os.replace(tmp, path)


def fetch_window(url: str, bounds_wgs84: tuple[float, float, float, float], cache_dir) -> Clip:
    """Clip the source to the lon/lat bounds; cache the clip so a second run does not fetch."""
    cached = _cache_path(cache_dir, url, str(bounds_wgs84), ".tif")
    if not cached.exists():
        with rasterio.open("/vsicurl/" + url if _is_remote(url) else url) as src:
            b = transform_bounds("EPSG:4326", src.crs, *bounds_wgs84)
            try:
                win = src.window(*b).round_offsets().round_lengths().intersection(Window(0, 0, src.width, src.height))
            except WindowError:  # the tile does not reach the bounds
                return Clip(np.empty((0, 0), np.uint8), None, None, None)
            array = src.read(1, window=win)
            profile = dict(driver="GTiff", width=array.shape[1], height=array.shape[0], count=1,
                           dtype=array.dtype, crs=src.crs, transform=src.window_transform(win),
                           nodata=src.nodata, compress="deflate")

        def write(tmp):
            with rasterio.open(tmp, "w", **profile) as dst:
                dst.write(array, 1)
        _write_atomically(cached, write)
    with rasterio.open(cached) as c:
        return Clip(c.read(1), c.transform, c.crs, c.nodata)


def fetch_file(url: str, cache_dir) -> Path:
    """A whole small file (e.g. GeoJSON), downloaded once into the cache."""
    if not _is_remote(url):
        return Path(url)
    cached = _cache_path(cache_dir, url, "", Path(url).suffix)
    if not cached.exists():
        def write(tmp):
            with urllib.request.urlopen(url, timeout=120) as r:
                tmp.write_bytes(r.read())
        _write_atomically(cached, write)
    return cached
