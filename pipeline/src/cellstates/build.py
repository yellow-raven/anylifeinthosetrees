"""Build one site: pull the layers, compute FAO verdicts and cell states, write outputs."""
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform, transform_bounds, transform_geom

from . import rules
from .fetch import fetch_file, fetch_window
from .rules import LandUse, State
from .sources import Sources
from .textures import write_outputs

CELL_M = 10                 # grid unit visitors read; see README "Grid unit"
CELL_HA = CELL_M * CELL_M / 10_000
FETCH_MARGIN_DEG = 0.002    # read a little beyond the grid so resampling has neighbours
WORLDCOVER_TREES = 10
WORLDCOVER_WATER = 80
HANSEN_COVER_2000 = 10      # % tree cover in 2000 for the Hansen "trees in 2000" layer


@dataclass
class Grid:
    crs: str
    transform: rasterio.Affine
    width: int
    height: int

    @property
    def shape(self):
        return (self.height, self.width)


def utm_crs(lon: float, lat: float) -> str:
    zone = int((lon + 180) // 6) + 1
    return f"EPSG:{32600 + zone if lat >= 0 else 32700 + zone}"


def site_grid(geometry: dict) -> Grid:
    """A 10 m grid in the site's UTM zone, snapped outward around the boundary."""
    lons, lats = zip(*_all_coords(geometry))
    crs = utm_crs((min(lons) + max(lons)) / 2, (min(lats) + max(lats)) / 2)
    w, s, e, n = transform_bounds("EPSG:4326", crs, min(lons), min(lats), max(lons), max(lats), densify_pts=21)
    left, bottom = math.floor(w / CELL_M) * CELL_M, math.floor(s / CELL_M) * CELL_M
    right, top = math.ceil(e / CELL_M) * CELL_M, math.ceil(n / CELL_M) * CELL_M
    return Grid(crs, from_origin(left, top, CELL_M, CELL_M), int((right - left) // CELL_M), int((top - bottom) // CELL_M))


def _all_coords(geometry):
    def walk(c):
        if isinstance(c[0], (int, float)):
            yield c[:2]
        else:
            for x in c:
                yield from walk(x)
    yield from walk(geometry["coordinates"])


def _fetch_bounds(grid: Grid):
    w, s, e, n = rasterio.transform.array_bounds(grid.height, grid.width, grid.transform)
    w, s, e, n = transform_bounds(grid.crs, "EPSG:4326", w, s, e, n, densify_pts=21)
    m = FETCH_MARGIN_DEG
    return (w - m, s - m, e + m, n + m)


def _onto_grid(tiles, grid, cache_dir, resampling, prepare=None):
    """Mosaic the tiles' clips onto the grid; NaN where no tile covers a cell."""
    out = np.full(grid.shape, np.nan, np.float32)
    for url in tiles:
        clip = fetch_window(url, _fetch_bounds(grid), cache_dir)
        if clip.array.size == 0:
            continue
        src = prepare(clip.array) if prepare else clip.array.astype(np.float32)
        nodata = None if prepare else clip.nodata
        dst = np.full(grid.shape, np.nan, np.float32)
        reproject(src, dst, src_transform=clip.transform, src_crs=clip.crs, src_nodata=nodata,
                  dst_transform=grid.transform, dst_crs=grid.crs, dst_nodata=np.nan, resampling=resampling)
        fill = np.isnan(out) & ~np.isnan(dst)
        out[fill] = dst[fill]
    return out


def build_site(boundary_path, land_use: str, out_dir, sources: Sources, cache_dir) -> dict:
    """Compute and write one site's textures, quick-look and summary. Returns the summary."""
    if land_use not in LandUse.ALL:
        raise ValueError(f"unknown land use {land_use!r}; one of {LandUse.ALL}")
    feature = json.loads(Path(boundary_path).read_text())
    if feature.get("type") == "FeatureCollection":
        feature = feature["features"][0]
    props = feature.get("properties") or {}
    site_id = props.get("id") or Path(boundary_path).stem
    grid = site_grid(feature["geometry"])
    inside = rasterize([transform_geom("EPSG:4326", grid.crs, feature["geometry"])], out_shape=grid.shape,
                       transform=grid.transform, fill=0, default_value=1, dtype=np.uint8).astype(bool)

    # Canopy: the 0/1 "at least 5 m" mask of every 1 m pixel, averaged onto 10 m cells.
    cover = _onto_grid(sources.chm_1m, grid, cache_dir, Resampling.average,
                       prepare=lambda h: (h >= rules.TALL_M).astype(np.float32))
    wc = _onto_grid(sources.worldcover, grid, cache_dir, Resampling.nearest)
    tc2000 = _onto_grid(sources.hansen_treecover2000, grid, cache_dir, Resampling.nearest)
    loss = _onto_grid(sources.hansen_lossyear, grid, cache_dir, Resampling.nearest)
    for name, layer in [("canopy height", cover), ("WorldCover", wc), ("Hansen tree cover", tc2000), ("Hansen loss year", loss)]:
        if np.isnan(layer[inside]).any():
            raise ValueError(f"{name} does not cover every cell inside the boundary")
    cover, wc, tc2000, loss = (np.nan_to_num(a) for a in (cover, wc, tc2000, loss))

    sat_trees = wc == WORLDCOVER_TREES
    water = wc == WORLDCOVER_WATER
    meets = cover > rules.COVER_SHARE
    fao = rules.fao_forest(cover, land_use)
    state = rules.cell_states(cover, sat_trees, land_use)
    state[~inside] = State.OUTSIDE
    loss_year = loss.astype(np.uint8)
    layers = {
        "inside": inside,
        "fao-forest": fao & inside,
        "satellite-trees": sat_trees & inside,
        "canopy-5m-over-10pct": meets & inside,
        "land-use-excluded": np.full(grid.shape, land_use in LandUse.EXCLUDED) & inside,
        "water": water & inside,
        "hansen-cover-2000": (tc2000 >= HANSEN_COVER_2000) & inside,
        "hansen-loss": (loss_year > 0) & inside,
    }
    summary = _summary(site_id, props, land_use, grid, inside, water, state, sat_trees, meets, loss_year, sources)
    summary["canopy_imagery_dates"] = _imagery_dates(sources.chm_metadata, grid, inside, cache_dir)
    write_outputs(Path(out_dir) / site_id, state, layers, loss_year, land_use, summary)
    return summary


def _imagery_dates(metadata_files, grid, inside, cache_dir):
    """Acquisition dates of the canopy imagery under the site, from Meta's metadata polygons."""
    dates = set()
    for url in metadata_files:
        for f in json.loads(fetch_file(url, cache_dir).read_text())["features"]:
            hit = rasterize([transform_geom("EPSG:4326", grid.crs, f["geometry"])], out_shape=grid.shape,
                            transform=grid.transform, fill=0, default_value=1, dtype=np.uint8, all_touched=True)
            if (hit.astype(bool) & inside).any():
                dates.add(f["properties"]["acq_date"])
    return sorted(dates)


def _area(mask):
    cells = int(mask.sum())
    return {"cells": cells, "ha": round(cells * CELL_HA, 2)}


def _summary(site_id, props, land_use, grid, inside, water, state, sat_trees, meets, loss_year, sources):
    land = inside & ~water
    trees = sat_trees & land
    erased = (state == State.ERASED_BY_USE) & land
    counted = np.isin(state, [State.AGREE_FOREST, State.COUNTED_BY_RULE]) & land
    n_trees = int(trees.sum())

    def share(mask):
        return {**_area(mask), "share": round(int(mask.sum()) / n_trees, 4) if n_trees else None}

    w, s, e, n = rasterio.transform.array_bounds(grid.height, grid.width, grid.transform)
    corners_x, corners_y = transform(grid.crs, "EPSG:4326", [w, e, e, w], [n, n, s, s])
    years = {str(2000 + int(y)): _area((loss_year == y) & land)["ha"] for y in np.unique(loss_year[land]) if y > 0}
    return {
        "site": site_id,
        "name": props.get("name", site_id),
        "provisional_boundary": bool(props.get("provisional", False)),
        "land_use": land_use,
        "grid": {
            "crs": grid.crs, "cell_m": CELL_M, "width": grid.width, "height": grid.height,
            "transform": list(grid.transform)[:6],
            "corners_lonlat": [[round(x, 6), round(y, 6)] for x, y in zip(corners_x, corners_y)],
        },
        "inside": _area(inside),
        "land": _area(land),
        "water": _area(water & inside),
        "states": {State.NAMES[k]: _area((state == k) & inside) for k in State.NAMES if k != State.OUTSIDE},
        "trees": {
            "definition": "WorldCover 2021 class 'Tree cover', inside the boundary, water excluded",
            "satellite_trees": _area(trees),
            "erased": share(erased),
            "counted": share(counted),
            "meets_fao_tree_thresholds": _area(meets & land),
            "meets_fao_tree_thresholds_but_excluded_by_use": _area(meets & land) if land_use in LandUse.EXCLUDED else _area(np.zeros_like(land)),
        },
        "hansen_loss": {"total": _area((loss_year > 0) & land), "ha_by_year": years},
        "sources": {
            "chm_1m": sources.chm_1m, "worldcover": sources.worldcover,
            "hansen_treecover2000": sources.hansen_treecover2000, "hansen_lossyear": sources.hansen_lossyear,
        },
    }

