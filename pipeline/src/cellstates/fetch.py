"""Read the part of a remote raster that covers a site, with an on-disk cache."""
import hashlib
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import Window


@dataclass
class Clip:
    array: np.ndarray
    transform: rasterio.Affine
    crs: rasterio.crs.CRS
    nodata: float | None


def _open_path(url: str) -> str:
    return "/vsicurl/" + url if url.startswith(("http://", "https://")) else url


def fetch_window(url: str, bounds_wgs84: tuple[float, float, float, float], cache_dir) -> Clip:
    """Clip the source to the lon/lat bounds; cache the clip so a second run does not fetch."""
    cache_dir = Path(cache_dir)
    key = hashlib.sha256(f"{url}|{bounds_wgs84}".encode()).hexdigest()[:16]
    cached = cache_dir / f"{Path(url).stem}-{key}.tif"
    if not cached.exists():
        with rasterio.open(_open_path(url)) as src:
            b = transform_bounds("EPSG:4326", src.crs, *bounds_wgs84)
            win = src.window(*b).round_offsets().round_lengths()
            win = win.intersection(Window(0, 0, src.width, src.height))
            array = src.read(1, window=win)
            profile = dict(driver="GTiff", width=array.shape[1], height=array.shape[0], count=1,
                           dtype=array.dtype, crs=src.crs, transform=src.window_transform(win),
                           nodata=src.nodata, compress="deflate")
        cache_dir.mkdir(parents=True, exist_ok=True)
        tmp = cached.with_suffix(".tmp")
        with rasterio.open(tmp, "w", **profile) as dst:
            dst.write(array, 1)
        os.replace(tmp, cached)
    with rasterio.open(cached) as c:
        return Clip(c.read(1), c.transform, c.crs, c.nodata)


def fetch_file(url: str, cache_dir) -> Path:
    """A whole small file (e.g. GeoJSON), downloaded once into the cache."""
    if not url.startswith(("http://", "https://")):
        return Path(url)
    cache_dir = Path(cache_dir)
    key = hashlib.sha256(url.encode()).hexdigest()[:16]
    cached = cache_dir / f"{Path(url).stem}-{key}{Path(url).suffix}"
    if not cached.exists():
        cache_dir.mkdir(parents=True, exist_ok=True)
        tmp = cached.with_suffix(".tmp")
        with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
            f.write(r.read())
        os.replace(tmp, cached)
    return cached
