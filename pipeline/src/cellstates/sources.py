"""Public, no-account tile URLs for the layers covering a lon/lat box."""
import math
from dataclasses import dataclass, field


@dataclass
class Sources:
    """Where each layer is read from: lists of tiles (URLs or local paths)."""
    chm_1m: list[str]
    worldcover: list[str]
    hansen_treecover2000: list[str]
    hansen_lossyear: list[str]
    chm_metadata: list[str] = field(default_factory=list)


WORLDCOVER = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
HANSEN = "https://storage.googleapis.com/earthenginepartners-hansen/GFC-2023-v1.11/Hansen_GFC-2023-v1.11_{layer}_{tile}.tif"
CHM = "https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3"
CHM_ZOOM = 10  # the 1 m tiles are keyed by zoom-10 quadkeys


def _tile_origins(lo, hi, size):
    start = math.floor(lo / size) * size
    return [start + i * size for i in range(int(math.floor(hi / size) - start / size) + 1)]


def worldcover_tiles(w, s, e, n):
    """3 x 3 degree tiles named by their south-west corner, e.g. N42W081."""
    return [f"{'N' if lat >= 0 else 'S'}{abs(lat):02d}{'E' if lon >= 0 else 'W'}{abs(lon):03d}"
            for lat in _tile_origins(s, n, 3) for lon in _tile_origins(w, e, 3)]


def hansen_tiles(w, s, e, n):
    """10 x 10 degree tiles named by their north-west corner, e.g. 50N_080W."""
    return [f"{abs(top):02d}{'N' if top >= 0 else 'S'}_{abs(lon):03d}{'E' if lon >= 0 else 'W'}"
            for top in [b + 10 for b in reversed(_tile_origins(s, n, 10))] for lon in _tile_origins(w, e, 10)]


def _tile_xy(lon, lat, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return min(x, n - 1), min(y, n - 1)


def _quadkey(x, y, z):
    return "".join(str(((x >> i) & 1) + 2 * ((y >> i) & 1)) for i in range(z - 1, -1, -1))


def chm_quadkeys(w, s, e, n, z=CHM_ZOOM):
    x0, y0 = _tile_xy(w, n, z)
    x1, y1 = _tile_xy(e, s, z)
    return [_quadkey(x, y, z) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


def public_sources(bounds) -> Sources:
    w, s, e, n = bounds
    hansen = hansen_tiles(w, s, e, n)
    keys = chm_quadkeys(w, s, e, n)
    return Sources(
        chm_1m=[f"{CHM}/chm/{q}.tif" for q in keys],
        chm_metadata=[f"{CHM}/metadata/{q}.geojson" for q in keys],
        worldcover=[WORLDCOVER.format(tile=t) for t in worldcover_tiles(w, s, e, n)],
        hansen_treecover2000=[HANSEN.format(layer="treecover2000", tile=t) for t in hansen],
        hansen_lossyear=[HANSEN.format(layer="lossyear", tile=t) for t in hansen],
    )
