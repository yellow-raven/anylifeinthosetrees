"""Build one site: pull the layers, compute FAO verdicts and cell states, write outputs."""
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import array_bounds, from_origin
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
class Boundary:
    site_id: str
    properties: dict
    geometry: dict  # GeoJSON geometry, lon/lat

    @classmethod
    def load(cls, path) -> "Boundary":
        feature = json.loads(Path(path).read_text())
        if feature.get("type") == "FeatureCollection":
            feature = feature["features"][0]
        props = feature.get("properties") or {}
        return cls(props.get("id") or Path(path).stem, props, feature["geometry"])

    def bounds(self) -> tuple[float, float, float, float]:
        """West, south, east, north in degrees."""
        lons, lats = [], []

        def walk(c):
            if isinstance(c[0], (int, float)):
                lons.append(c[0])
                lats.append(c[1])
            else:
                for x in c:
                    walk(x)
        walk(self.geometry["coordinates"])
        return min(lons), min(lats), max(lons), max(lats)


@dataclass
class Grid:
    crs: str
    transform: rasterio.Affine
    width: int
    height: int

    @classmethod
    def around(cls, boundary: Boundary) -> "Grid":
        """A 10 m grid in the site's UTM zone, snapped outward around the boundary."""
        w, s, e, n = boundary.bounds()
        crs = utm_crs((w + e) / 2, (s + n) / 2)
        x0, y0, x1, y1 = transform_bounds("EPSG:4326", crs, w, s, e, n, densify_pts=21)
        left, bottom = math.floor(x0 / CELL_M) * CELL_M, math.floor(y0 / CELL_M) * CELL_M
        right, top = math.ceil(x1 / CELL_M) * CELL_M, math.ceil(y1 / CELL_M) * CELL_M
        return cls(crs, from_origin(left, top, CELL_M, CELL_M), int((right - left) // CELL_M), int((top - bottom) // CELL_M))

    @property
    def shape(self):
        return (self.height, self.width)

    def bounds(self):
        """West, south, east, north in grid coordinates."""
        return array_bounds(self.height, self.width, self.transform)

    def bounds_wgs84(self, margin_deg=0.0):
        w, s, e, n = transform_bounds(self.crs, "EPSG:4326", *self.bounds(), densify_pts=21)
        return (w - margin_deg, s - margin_deg, e + margin_deg, n + margin_deg)

    def mask(self, geometry: dict, all_touched=False) -> np.ndarray:
        """Cells covered by a lon/lat GeoJSON geometry."""
        return rasterize([transform_geom("EPSG:4326", self.crs, geometry)], out_shape=self.shape,
                         transform=self.transform, fill=0, default_value=1, dtype=np.uint8,
                         all_touched=all_touched).astype(bool)

    def resample(self, array, clip, resampling, src_nodata) -> np.ndarray:
        """Reproject a clip's array onto the grid; NaN where it has no data."""
        dst = np.full(self.shape, np.nan, np.float32)
        reproject(array, dst, src_transform=clip.transform, src_crs=clip.crs, src_nodata=src_nodata,
                  dst_transform=self.transform, dst_crs=self.crs, dst_nodata=np.nan, resampling=resampling)
        return dst


def utm_crs(lon: float, lat: float) -> str:
    zone = int((lon + 180) // 6) + 1
    return f"EPSG:{32600 + zone if lat >= 0 else 32700 + zone}"


def _mosaic(tiles, grid: Grid, cache_dir, to_grid) -> np.ndarray:
    """Each tile's clip onto the grid via `to_grid(clip)`; the first tile with data wins."""
    out = np.full(grid.shape, np.nan, np.float32)
    for url in tiles:
        clip = fetch_window(url, grid.bounds_wgs84(FETCH_MARGIN_DEG), cache_dir)
        if clip.array.size == 0:
            continue
        layer = to_grid(clip)
        fill = np.isnan(out) & ~np.isnan(layer)
        out[fill] = layer[fill]
    return out


def _canopy_share(clip, grid):
    def to_cells(tall):
        return grid.resample(tall, clip, Resampling.average, src_nodata=np.nan)
    return rules.canopy_cover_share(clip.array, to_cells)


def _nearest(clip, grid):
    return grid.resample(clip.array.astype(np.float32), clip, Resampling.nearest, src_nodata=clip.nodata)


def build_site(boundary_path, land_use: str, out_dir, sources: Sources, cache_dir) -> dict:
    """Compute and write one site's textures, quick-look and summary. Returns the summary."""
    if land_use not in LandUse.ALL:
        raise ValueError(f"unknown land use {land_use!r}; one of {LandUse.ALL}")
    boundary = Boundary.load(boundary_path)
    grid = Grid.around(boundary)
    inside = grid.mask(boundary.geometry)

    cover_share = _mosaic(sources.chm_1m, grid, cache_dir, lambda c: _canopy_share(c, grid))
    worldcover = _mosaic(sources.worldcover, grid, cache_dir, lambda c: _nearest(c, grid))
    hansen_cover = _mosaic(sources.hansen_treecover2000, grid, cache_dir, lambda c: _nearest(c, grid))
    hansen_loss = _mosaic(sources.hansen_lossyear, grid, cache_dir, lambda c: _nearest(c, grid))
    for name, layer in [("canopy height", cover_share), ("WorldCover", worldcover),
                        ("Hansen tree cover", hansen_cover), ("Hansen loss year", hansen_loss)]:
        if np.isnan(layer[inside]).any():
            raise ValueError(f"{name} does not cover every cell inside the boundary")
    cover_share, worldcover, hansen_cover, hansen_loss = (
        np.nan_to_num(a) for a in (cover_share, worldcover, hansen_cover, hansen_loss))

    worldcover_class = np.where(inside, worldcover, 0).astype(np.uint8)
    sat_trees = worldcover == WORLDCOVER_TREES
    water = worldcover == WORLDCOVER_WATER
    meets_thresholds = rules.meets_tree_thresholds(cover_share)
    state = rules.cell_states(cover_share, sat_trees, land_use)
    state[~inside] = State.OUTSIDE
    loss_year = np.where(inside, hansen_loss, 0).astype(np.uint8)
    layers = {
        "inside": inside,
        "fao-forest": rules.fao_forest(cover_share, land_use) & inside,
        "satellite-trees": sat_trees & inside,
        "canopy-5m-over-10pct": meets_thresholds & inside,
        "land-use-excluded": np.full(grid.shape, land_use in LandUse.EXCLUDED) & inside,
        "water": water & inside,
        "hansen-cover-2000": (hansen_cover >= HANSEN_COVER_2000) & inside,
        "hansen-loss": (loss_year > 0) & inside,
    }
    summary = _summary(boundary, land_use, grid, state, layers, loss_year, sources)
    summary["canopy_imagery_dates"] = _imagery_dates(sources.chm_metadata, grid, inside, cache_dir)
    write_outputs(Path(out_dir) / boundary.site_id, state, layers, loss_year, worldcover_class, land_use, summary)
    return summary


def _imagery_dates(metadata_files, grid: Grid, inside, cache_dir):
    """Acquisition dates of the canopy imagery under the site, from Meta's metadata polygons."""
    dates = set()
    for url in metadata_files:
        for f in json.loads(fetch_file(url, cache_dir).read_text())["features"]:
            if (grid.mask(f["geometry"], all_touched=True) & inside).any():
                dates.add(f["properties"]["acq_date"])
    return sorted(dates)


def _area(mask):
    cells = int(mask.sum())
    return {"cells": cells, "ha": round(cells * CELL_HA, 2)}


def _summary(boundary: Boundary, land_use, grid: Grid, state, layers, loss_year, sources: Sources):
    inside = layers["inside"]
    land = inside & ~layers["water"]
    trees = layers["satellite-trees"] & land
    n_trees = int(trees.sum())

    def area_and_share_of_trees(mask):
        return {**_area(mask), "share": round(int(mask.sum()) / n_trees, 4) if n_trees else None}

    meets = _area(layers["canopy-5m-over-10pct"] & land)
    w, s, e, n = grid.bounds()
    corner_lons, corner_lats = transform(grid.crs, "EPSG:4326", [w, e, e, w], [n, n, s, s])
    return {
        "site": boundary.site_id,
        "name": boundary.properties.get("name", boundary.site_id),
        "provisional_boundary": bool(boundary.properties.get("provisional", False)),
        "land_use": land_use,
        "grid": {
            "crs": grid.crs, "cell_m": CELL_M, "width": grid.width, "height": grid.height,
            "transform": list(grid.transform)[:6],
            "corners_lonlat": [[round(x, 6), round(y, 6)] for x, y in zip(corner_lons, corner_lats)],
        },
        "inside": _area(inside),
        "land": _area(land),
        "water": _area(layers["water"]),
        "states": {State.NAMES[k]: _area(state == k) for k in State.NAMES if k != State.OUTSIDE},
        "trees": {
            "definition": "WorldCover 2021 class 'Tree cover', inside the boundary, water excluded",
            "satellite_trees": _area(trees),
            "erased": area_and_share_of_trees((state == State.ERASED_BY_USE) & land),
            "counted": area_and_share_of_trees(np.isin(state, [State.AGREE_FOREST, State.COUNTED_BY_RULE]) & land),
            "meets_fao_tree_thresholds": meets,
            "meets_fao_tree_thresholds_but_excluded_by_use": meets if land_use in LandUse.EXCLUDED else _area(np.zeros_like(land)),
        },
        "hansen_loss": {
            "total": _area((loss_year > 0) & land),
            "ha_by_year": {str(2000 + int(y)): _area((loss_year == y) & land)["ha"]
                           for y in np.unique(loss_year[land]) if y > 0},
        },
        "sources": asdict(sources),
    }
