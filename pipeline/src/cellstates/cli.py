"""cellstates build SITE.geojson --land-use urban [--out out] [--cache .cache]"""
import argparse
import sys
from pathlib import Path

from .build import Boundary, build_site
from .rules import LandUse
from .sources import public_sources


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cellstates", description="FAO forest verdicts and cell states for a site.")
    commands = parser.add_subparsers(dest="cmd", required=True)
    build = commands.add_parser("build", help="pull the layers for a site and write its textures and summary")
    build.add_argument("boundary", help="GeoJSON Feature (lon/lat) with the site boundary")
    build.add_argument("--land-use", required=True, choices=LandUse.ALL, help="hand-set land-use label for the site")
    build.add_argument("--out", default="out", help="output folder; the site's files go in OUT/<site id>/")
    build.add_argument("--cache", default=".cache", help="download cache; a second run reads from here")
    args = parser.parse_args(argv)

    summary = build_site(args.boundary, args.land_use, args.out, public_sources(Boundary.load(args.boundary).bounds()), args.cache)
    trees = summary["trees"]
    print(f"{summary['name']}: {summary['inside']['ha']} ha inside, {trees['satellite_trees']['ha']} ha satellite trees; "
          f"erased {trees['erased']['ha']} ha ({trees['erased']['share']}), "
          f"counted {trees['counted']['ha']} ha ({trees['counted']['share']})")
    print(f"wrote {Path(args.out) / summary['site']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
