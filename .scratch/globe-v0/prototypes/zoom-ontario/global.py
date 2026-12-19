"""THROWAWAY PROTOTYPE. Four global forest maps on a 0.1 degree grid, read from the maps' own
low-resolution overviews (no accounts, no full downloads). Each cell: share of land each map calls forest.
WorldCover 2021, WorldCover 2020 (tree class), Esri 2021 (trees), Meta CHM v2 (mean height >= 5 m; overviews
are averaged heights, so this is a proxy). Writes site/globalA.png, site/globalB.png. ~30-60 min."""
import os, sys, re, threading, urllib.request, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np, rasterio
from pyproj import Transformer
from PIL import Image

os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='2')
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, '.cache'); OUT = os.path.join(HERE, 'site')
RES = 0.1; W, H = 3600, 1800
acc = {k: np.zeros((2, H * W), np.float64) for k in ('wc21', 'wc20', 'esri', 'meta')}   # [forest, land/valid]
lock = threading.Lock()

def s3list(bucket, prefix, rx):
    keys, tok = [], None
    while True:
        u = f'https://{bucket}/?list-type=2&prefix={prefix}&max-keys=1000' + (f'&continuation-token={urllib.parse.quote(tok)}' if tok else '')
        x = urllib.request.urlopen(u, timeout=60).read().decode()
        keys += [k for k in re.findall(r'<Key>([^<]+)</Key>', x) if re.search(rx, k)]
        m = re.search(r'<NextContinuationToken>([^<]+)<', x)
        if not m: return keys
        tok = m.group(1)
import urllib.parse

def add(name, lon, lat, forest, valid):
    ix = np.clip(((lon + 180) / RES).astype(np.int64), 0, W - 1); iy = np.clip(((90 - lat) / RES).astype(np.int64), 0, H - 1)
    idx = iy * W + ix
    u, inv = np.unique(idx, return_inverse=True)
    f = np.bincount(inv, weights=forest.astype(np.float64), minlength=len(u)); v = np.bincount(inv, weights=valid.astype(np.float64), minlength=len(u))
    with lock:
        acc[name][0, u] += f; acc[name][1, u] += v

def worldcover(name, url):
    with rasterio.open('/vsicurl/' + url, overview_level=4) as s:
        a = s.read(1); t = s.transform
    a = a[::2, ::2]; h, w = a.shape
    cols = np.arange(w) * 2 + 1; rows = np.arange(h) * 2 + 1
    lon = np.broadcast_to(t.c + cols * t.a, (h, w)).ravel(); lat = np.broadcast_to((t.f + rows * t.e)[:, None], (h, w)).ravel()
    a = a.ravel(); land = (a != 0) & (a != 80)
    add(name, lon[land], lat[land], a[land] == 10, np.ones(land.sum(), bool))

def esri(url):
    with rasterio.open('/vsicurl/' + url, overview_level=4) as s:
        a = s.read(1); t = s.transform; crs = s.crs
    a = a[::2, ::2]; h, w = a.shape
    xs = t.c + (np.arange(w) * 2 + 1) * t.a; ys = t.f + (np.arange(h) * 2 + 1) * t.e
    X, Y = np.meshgrid(xs, ys); a = a.ravel(); land = (a != 0) & (a != 1)
    lon, lat = Transformer.from_crs(crs, 'EPSG:4326', always_xy=True).transform(X.ravel()[land], Y.ravel()[land])
    ok = np.isfinite(lon)
    add('esri', lon[ok], lat[ok], a[land][ok] == 2, np.ones(ok.sum(), bool))

def meta(url):
    with rasterio.open('/vsicurl/' + url, overview_level=4) as s:
        a = s.read(1); t = s.transform
    a = a[::2, ::2]; h, w = a.shape
    xs = t.c + (np.arange(w) * 2 + 1) * t.a; ys = t.f + (np.arange(h) * 2 + 1) * t.e
    X, Y = np.meshgrid(xs, ys); a = a.ravel(); v = a != 255
    lon = X.ravel()[v] / 6378137 * 180 / np.pi; lat = np.degrees(2 * np.arctan(np.exp(Y.ravel()[v] / 6378137)) - np.pi / 2)
    add('meta', lon, lat, a[v] >= 5, np.ones(v.sum(), bool))   # valid includes water (0 m); normalised by land share later

jobs = []
for k in s3list('esa-worldcover.s3.eu-central-1.amazonaws.com', 'v200/2021/map/', r'_Map\.tif$'):
    jobs.append((worldcover, ('wc21', 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/' + k)))
for k in s3list('esa-worldcover.s3.eu-central-1.amazonaws.com', 'v100/2020/map/', r'_Map\.tif$'):
    jobs.append((worldcover, ('wc20', 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/' + k)))
for k in s3list('io-10m-annual-lulc.s3.amazonaws.com', '', r'^\w+_2021\.tif$'):
    jobs.append((esri, ('https://io-10m-annual-lulc.s3.amazonaws.com/' + k,)))
for k in s3list('dataforgood-fb-data.s3.amazonaws.com', 'forests/v2/global/dinov3_global_chm_v2_ml3_10m_mean/chm/', r'\.tif$'):
    jobs.append((meta, ('https://dataforgood-fb-data.s3.amazonaws.com/' + k,)))
print('jobs', len(jobs), flush=True)
t0 = time.time(); done = 0; fails = []
with ThreadPoolExecutor(32) as ex:
    fut = {ex.submit(f, *a): a for f, a in jobs}
    for f in as_completed(fut):
        done += 1
        try: f.result()
        except Exception as e: fails.append((fut[f], str(e)[:120]))
        if done % 200 == 0: print(done, len(jobs), round(time.time() - t0), 's', len(fails), 'fails', flush=True)
np.savez_compressed(os.path.join(CACHE, 'global_acc.npz'), **acc)
print('fails', len(fails), fails[:5], flush=True)

def frac(k):
    f, v = acc[k]; return np.where(v > 0, f / np.maximum(v, 1), 0).reshape(H, W)
wc21, wc20, es = frac('wc21'), frac('wc20'), frac('esri')
# land share from WorldCover overview samples per cell vs. expected samples (approximate)
mv = acc['meta'][1].reshape(H, W); mf = acc['meta'][0].reshape(H, W)
landcount = acc['wc21'][1].reshape(H, W)
lat = 90 - (np.arange(H) + .5) * RES
expected = (RES / (0.0026667 * 2)) ** 2 * np.ones((H, W))      # WorldCover samples per full-land cell
landshare = np.clip(landcount / expected, 0, 1)
me = np.where(mv > 0, np.clip(mf / np.maximum(mv * np.maximum(landshare, .05), 1), 0, 1), 0)
hot = np.clip(me - (wc21 + wc20 + es) / 3, 0, 1)
has = (landcount > 0)
b = lambda x: (np.clip(x, 0, 1) * 255).round().astype(np.uint8)
Image.fromarray(np.dstack([b(wc21), b(wc20), b(es), b(landshare * has)]), 'RGBA').save(os.path.join(OUT, 'globalA.png'), optimize=True)
Image.fromarray(np.dstack([b(me), b(hot), b((mv > 0) * 1.), b(has * 1.)]), 'RGBA').save(os.path.join(OUT, 'globalB.png'), optimize=True)
print('done', round(time.time() - t0), 's', flush=True)
