"""THROWAWAY PROTOTYPE. Equirectangular world texture for the shader version.
R = FAOSTAT 2020 forest share (0-250, 255 = no figure), G = land (255) / water (0), B = country id (1-254, for borders).
Needs site/countries.json and site/lakes.json from build.py."""
import json, os, random
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
Wd, Hd = 8192, 4096
r = Image.new('L', (Wd, Hd), 0); g = Image.new('L', (Wd, Hd), 0); b = Image.new('L', (Wd, Hd), 0)
dr, dg, db = ImageDraw.Draw(r), ImageDraw.Draw(g), ImageDraw.Draw(b)
xy = lambda ring: [((x + 180) / 360 * Wd, (90 - y) / 180 * Hd) for x, y in ring]
def polys(geom):
    return [geom['coordinates']] if geom['type'] == 'Polygon' else geom['coordinates']
names = [None]
for f in json.load(open(os.path.join(HERE, 'site/countries.json')))['features']:
    s = f['properties']['forest']; cid = len(names); names.append([f['properties']['name'], s])
    for poly in polys(f['geometry']):
        for i, ring in enumerate(poly):
            fill = i == 0
            dr.polygon(xy(ring), fill=(255 if s < 0 else round(min(s, 1) * 250)) if fill else 255)
            dg.polygon(xy(ring), fill=255 if fill else 0)
            db.polygon(xy(ring), fill=cid if fill else 0)
for f in json.load(open(os.path.join(HERE, '.cache/ne_50m_lakes.geojson')))['features']:
    for poly in polys(f['geometry']):
        dg.polygon(xy(poly[0]), fill=0)
Image.merge('RGB', (r, g, b)).save(os.path.join(HERE, 'site/world.png'), optimize=True)
json.dump(names, open(os.path.join(HERE, 'site/countries-index.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(names))
