"""THROWAWAY PROTOTYPE. Builds the data for the Southern Ontario zoom prototype.

Run:  python3 build.py   (needs rasterio, numpy, scipy, pillow; network, no accounts)
Writes PNGs and JSON into ./site/. Nothing here is production code.
"""
import json, math, os, sys, io, zipfile, csv, urllib.request
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.transform import from_origin
from scipy import ndimage
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'site')
CACHE = os.path.join(HERE, '.cache')
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)

# Box: Toronto, Oak Ridges Moraine, farmland north to Lake Simcoe's south shore.
W, S, E, N = -80.0, 43.3, -78.8, 44.3
PX = 40.0  # metres in web mercator (~29 m on the ground at 44N)

def merc(lon, lat):
    x = lon * 20037508.342789244 / 180
    y = math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137
    return x, y
x0, y1 = merc(W, N); x1, y0 = merc(E, S)
WIDTH = int(round((x1 - x0) / PX)); HEIGHT = int(round((y1 - y0) / PX))
DST_T = from_origin(x0, y1, PX, PX)
DST_CRS = 'EPSG:3857'
print('grid', WIDTH, HEIGHT)

def warp(url, resampling=Resampling.nearest, band=1, fn=None, src_nodata=None):
    """Read the window of a remote COG/GeoTIFF covering the box and warp it to the grid."""
    cache = os.path.join(CACHE, os.path.basename(url) + '.npy')
    if fn is None and os.path.exists(cache):
        return np.load(cache)
    with rasterio.open('/vsicurl/' + url) as src:
        b = transform_bounds('EPSG:4326', src.crs, W - .02, S - .02, E + .02, N + .02)
        win = src.window(*b).round_offsets().round_lengths()
        win = win.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
        arr = src.read(band, window=win)
        tr = src.window_transform(win)
        crs = src.crs
    if fn is not None:
        arr = fn(arr).astype('float32'); resampling = Resampling.average
    dst = np.zeros((HEIGHT, WIDTH), dtype='float32' if fn else arr.dtype)
    reproject(arr, dst, src_transform=tr, src_crs=crs, dst_transform=DST_T, dst_crs=DST_CRS,
              resampling=resampling, src_nodata=src_nodata)
    if fn is None:
        np.save(cache, dst)
    return dst

def cached(name, make):
    p = os.path.join(CACHE, name + '.npy')
    if os.path.exists(p): return np.load(p)
    a = make(); np.save(p, a); return a

H = 'https://storage.googleapis.com/earthenginepartners-hansen/'
WC = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/'

print('hansen'); tc = warp(H + 'GFC-2023-v1.11/Hansen_GFC-2023-v1.11_treecover2000_50N_080W.tif')
loss = warp(H + 'GFC-2023-v1.11/Hansen_GFC-2023-v1.11_lossyear_50N_080W.tif')
print('glclu'); gl = warp(H + 'GLCLU2000-2020/v2/2020/50N_080W.tif')
print('worldcover 2021'); wc21 = cached('wc21_tree', lambda: warp(WC + 'v200/2021/map/ESA_WorldCover_10m_2021_v200_N42W081_Map.tif', fn=lambda a: a == 10))
wc21_built = cached('wc21_built', lambda: warp(WC + 'v200/2021/map/ESA_WorldCover_10m_2021_v200_N42W081_Map.tif', fn=lambda a: a == 50))
wc21_crop = cached('wc21_crop', lambda: warp(WC + 'v200/2021/map/ESA_WorldCover_10m_2021_v200_N42W081_Map.tif', fn=lambda a: a == 40))
wc21_water = cached('wc21_water', lambda: warp(WC + 'v200/2021/map/ESA_WorldCover_10m_2021_v200_N42W081_Map.tif', fn=lambda a: a == 80))
print('worldcover 2020'); wc20 = cached('wc20_tree', lambda: warp(WC + 'v100/2020/map/ESA_WorldCover_10m_2020_v100_N42W081_Map.tif', fn=lambda a: a == 10))
print('esri'); esri = cached('esri_tree', lambda: warp('https://io-10m-annual-lulc.s3.amazonaws.com/17T_2021.tif', fn=lambda a: a == 2))
print('meta chm'); chm5 = cached('chm_5m', lambda: warp('https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3_10m_mean/chm/0302231.tif', fn=lambda a: (a >= 5) & (a != 255)))

# Each map's own answer to "is this forest?"
# FAO cover test (>10 % in 0.5 ha) applied to Meta heights: share of >=5 m cells in a ~70 m window.
chm_cover = ndimage.uniform_filter(chm5, size=3)
maps = [
    ('hansen', 'Hansen GFC: tree cover 2000 ≥10 %, not lost by 2021', (tc >= 10) & ~((loss >= 1) & (loss <= 21))),
    ('glad',   'GLAD land cover 2020: trees ≥5 m', ((gl >= 27) & (gl <= 48)) | ((gl >= 127) & (gl <= 148))),
    ('wc21',   'ESA WorldCover 2021: tree cover class', wc21 >= .5),
    ('wc20',   'ESA WorldCover 2020: tree cover class', wc20 >= .5),
    ('esri',   'Esri 10 m land cover 2021: trees', esri >= .5),
    ('meta',   'Meta canopy height v2: ≥5 m over >10 % of ~0.5 ha', (chm5 >= .5) & (chm_cover > .1)),
]
water = (wc21_water >= .5) | (gl >= 200) & (gl <= 211) | (gl == 254)
bits = np.zeros((HEIGHT, WIDTH), np.uint8)
for i, (_, _, m) in enumerate(maps):
    bits |= (m.astype(np.uint8) << i)
count = sum(m.astype(np.uint8) for _, _, m in maps)

# Land use (FAO excludes trees on predominantly agricultural or urban land):
# share of built-up / cropland within ~500 m, from WorldCover 2021.
k = 25  # 25 px * 40 m = 1 km window
built_share = ndimage.uniform_filter(wc21_built, size=k)
crop_share = ndimage.uniform_filter(wc21_crop, size=k)
# Urban land use: FAO counts trees in urban parks, gardens and settlements as "other land with tree cover", not forest.
# GHSL Degree of Urbanisation 2020 (JRC, CC BY 4.0, 1 km): classes 21-23 urban clusters, 30 urban centre.
# Download GHS_SMOD_E2020_GLOBE_R2023A_54009_1000_V2_0.zip from the JRC GHSL FTP and unzip into .cache/ghsl/.
with rasterio.open(os.path.join(CACHE, 'ghsl', 'GHS_SMOD_E2020_GLOBE_R2023A_54009_1000_V2_0.tif')) as src:
    smod = np.zeros((HEIGHT, WIDTH), np.uint8)
    reproject(rasterio.band(src, 1), smod, dst_transform=DST_T, dst_crs=DST_CRS, resampling=Resampling.nearest)
urban = smod >= 21
use = np.zeros((HEIGHT, WIDTH), np.uint8)
use[(built_share > .5) | urban] = 1
use[(crop_share > .5) & (use == 0)] = 2

# The globe's one definition: FAO thresholds on Hansen 2000 (no land use, no loss), fraction per ~1 km.
single = (tc >= 10).astype('float32')
f = 25
h2, w2 = HEIGHT // f, WIDTH // f
single_km = single[:h2 * f, :w2 * f].reshape(h2, f, w2, f).mean(axis=(1, 3))

# ---- images ----
def save(name, rgba):
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, name), optimize=True)

# data.png: R = bitmask of six maps, G = land use (0 none, 1 urban, 2 crop), B = water, A=255. Read in the page for hover.
data = np.dstack([bits, use, water.astype(np.uint8) * 255, np.full_like(bits, 255)])
save('data.png', data)

# fracA/fracB.png: each map's forest as 0/255, for GPU mipmaps (box averages = % forest in a square).
# A: Hansen, GLAD, WorldCover 2021, land. B: WorldCover 2020, Esri, Meta, canopy >=5 m on mostly built-up/cropland.
land = (~water).astype(np.uint8) * 255
mb = [(m & ~water).astype(np.uint8) * 255 for _, _, m in maps]
erased = (maps[5][2] & (use > 0) & ~water).astype(np.uint8) * 255
Image.fromarray(np.dstack([mb[0], mb[1], mb[2], land]), 'RGBA').save(os.path.join(OUT, 'fracA.png'), optimize=True)
Image.fromarray(np.dstack([mb[3], mb[4], mb[5], erased]), 'RGBA').save(os.path.join(OUT, 'fracB.png'), optimize=True)

# ---- FAO's verdict, cell by cell (a stand-in: satellites see cover, FAO also asks about land use and intent) ----
# Trees: Meta heights pass FAO's cover and height test (>=5 m over >10 % of ~0.5 ha).
trees = maps[5][2] & ~water
# Patch size: FAO forest spans more than 0.5 ha. A cell is 40 m in web mercator, ~29 m (~0.084 ha) on the ground here.
HA = (PX * math.cos(math.radians((S + N) / 2))) ** 2 / 1e4
lab, nlab = ndimage.label(trees & (use == 0))
sizes = np.bincount(lab.ravel()); big = sizes * HA >= .5; big[0] = False
fao_seen = big[lab]
# FAO forest with no trees: Hansen saw >=10 % cover in 2000 and loss in 2001-2021, no map sees trees now,
# and the land has not become city or farm. FAO counts clearcut land expected to regrow within 5 years as forest.
lost = (tc >= 10) & (loss >= 1) & (loss <= 21)
ghost = lost & ~trees & (wc21 < .5) & (use == 0) & ~water
young = (((gl >= 25) & (gl <= 26)) | ((gl >= 125) & (gl <= 126))) & ~trees & ~water
state = np.zeros((HEIGHT, WIDTH), np.uint8)
state[trees & (use == 0) & ~fao_seen] = 4   # trees, patch under 0.5 ha
state[trees & (use == 2)] = 3               # trees on mostly farmed land
state[trees & (use == 1)] = 2               # trees on mostly built-up land
state[fao_seen] = 1                         # FAO forest, trees present
state[ghost] = 5                            # FAO forest, no trees
not_counted = np.isin(state, (2, 3, 4))
# fracC.png: R = FAO forest with trees, G = trees FAO does not count, B = FAO forest without trees, A = land (mipmapped).
u8 = lambda m: m.astype(np.uint8) * 255
Image.fromarray(np.dstack([u8(fao_seen), u8(not_counted), u8(ghost), land]), 'RGBA').save(os.path.join(OUT, 'fracC.png'), optimize=True)
# verdict.png (hover only): R = state, G = Hansen loss year (1-21 = 2001-2021), B = young trees 3-5 m (GLAD).
lossyr = np.where(lost, loss, 0).astype(np.uint8)
Image.fromarray(np.dstack([state, lossyr, u8(young)]), 'RGB').save(os.path.join(OUT, 'verdict.png'), optimize=True)
verdict_ha = {k: round(float((state == v).sum() * HA)) for k, v in
              [('fao_forest_with_trees', 1), ('trees_on_urban_land', 2), ('trees_on_farmland', 3), ('trees_patch_under_half_ha', 4), ('fao_forest_without_trees', 5)]}
verdict_ha['young_trees_3_5m'] = round(float(young.sum() * HA))

# single.png: soft one-definition layer (displayed with linear resampling)
a = (np.clip(single_km, 0, 1) * 255).astype(np.uint8)
g = np.dstack([np.full_like(a, 120), np.full_like(a, 214), np.full_like(a, 150), a])
save('single.png', g)

stats = {
    'grid': [WIDTH, HEIGHT], 'px_m': PX,
    'corners': [[W, N], [E, N], [E, S], [W, S]],
    'maps': [{'id': i, 'label': l, 'share': round(float(m[~water].mean()), 4)} for i, l, m in maps],
    'count_hist': [int(((count == c) & ~water).sum()) for c in range(7)],
    'canopy_not_forest_share': round(float(((chm5 >= .5) & (use > 0) & ~water).sum() / (~water).sum()), 4),
    'single_share': round(float(single[~water].mean()), 4),
    'verdict_ha': verdict_ha,
    'urban_share_ghsl': round(float(urban[~water].mean()), 4),
}
json.dump(stats, open(os.path.join(OUT, 'stats.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(stats, indent=1, ensure_ascii=False))

# ---- countries, shaded by FAOSTAT forest share 2020 ----
ne = os.path.join(CACHE, 'ne_50m_admin_0_countries.geojson')
if not os.path.exists(ne):
    urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson', ne)
lakes = os.path.join(CACHE, 'ne_50m_lakes.geojson')
if not os.path.exists(lakes):
    urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_lakes.geojson', lakes)
fao_csv = sys.argv[1] if len(sys.argv) > 1 else os.path.join(CACHE, 'Inputs_LandUse_E_All_Data.csv')
share = {}
if os.path.exists(fao_csv):
    forest, land = {}, {}
    with open(fao_csv, encoding='latin-1') as fh:
        for r in csv.DictReader(fh):
            if r['Element'] != 'Area': continue
            code = r['Area Code (M49)'].strip("'")
            v = r.get('Y2020', '')
            if not v: continue
            if r['Item'] == 'Forest land': forest[code] = float(v)
            if r['Item'] == 'Land area': land[code] = float(v)
    share = {c: forest[c] / land[c] for c in forest if land.get(c)}
gj = json.load(open(ne))
feats = []
def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 3), round(c[1], 3)]
for ft in gj['features']:
    p = ft['properties']
    n3 = p.get('ISO_N3') if str(p.get('ISO_N3')) not in ('-99', '-099', 'None') else p.get('ISO_N3_EH')
    code = str(n3 or '').zfill(3)
    s = share.get(code)
    feats.append({'type': 'Feature', 'properties': {'name': p['NAME'], 'forest': round(s, 3) if s is not None else -1},
                  'geometry': {'type': ft['geometry']['type'], 'coordinates': rnd(ft['geometry']['coordinates'])}})
json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(OUT, 'countries.json'), 'w'), separators=(',', ':'))
lk = json.load(open(lakes))
lk['features'] = [{'type': 'Feature', 'properties': {}, 'geometry': {'type': f['geometry']['type'], 'coordinates': rnd(f['geometry']['coordinates'])}}
                  for f in lk['features'] if (f['properties'].get('scalerank') or 9) <= 2]
json.dump(lk, open(os.path.join(OUT, 'lakes.json'), 'w'), separators=(',', ':'))
print('countries with FAO share:', sum(1 for f in feats if f['properties']['forest'] >= 0), '/', len(feats))
