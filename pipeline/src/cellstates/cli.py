"""cellstates build SITE.geojson --land-use urban [--out out] [--cache .cache]"""
import argparse
import json
import sys
from pathlib import Path

from .build import build_site
from .rules import LandUse
from .sources import public_sources


def _bounds(geojson_path):
    f = json.loads(Path(geojson_path).read_text())
    geom = (f["features"][0] if f.get("type") == "FeatureCollection" else f)["geometry"]
    flat = []

    def walk(c):
        if isinstance(c[0], (int, float)):
            flat.append(c)
        else:
            for x in c:
                walk(x)
    walk(geom["coordinates"])
    lons, lats = [c[0] for c in flat], [c[1] for c in flat]
    return min(lons), min(lats), max(lons), max(lats)


def main(argv=None):
    p = argparse.ArgumentParser(prog="cellstates", description="FAO forest verdicts and cell states for a site.")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="pull the layers for a site and write its textures and summary")
    b.add_argument("boundary", help="GeoJSON Feature (lon/lat) with the site boundary")
    b.add_argument("--land-use", required=True, choices=LandUse.ALL, help="hand-set land-use label for the site")
    b.add_argument("--out", default="out", help="output folder; the site's files go in OUT/<site id>/")
    b.add_argument("--cache", default=".cache", help="download cache; a second run reads from here")
    args = p.parse_args(argv)

    summary = build_site(args.boundary, args.land_use, args.out, public_sources(_bounds(args.boundary)), args.cache)
    t = summary["trees"]
    print(f"{summary['name']}: {summary['inside']['ha']} ha inside, {t['satellite_trees']['ha']} ha satellite trees; "
          f"erased {t['erased']['ha']} ha ({t['erased']['share']}), counted {t['counted']['ha']} ha ({t['counted']['share']})")
    print(f"wrote {Path(args.out) / summary['site']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
