"""Write a site's textures, quick-look and summary.

All PNGs are lossless and carry no colour profile (no iCCP, sRGB, gAMA or cHRM chunk):
the bytes are data, not colours. Decode them with colour conversion and alpha
premultiplication off.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .rules import LandUse, State

# Cell texture, green channel bits.
FLAG_FAO_FOREST = 1 << 0
FLAG_SATELLITE_TREES = 1 << 1
FLAG_CANOPY = 1 << 2          # canopy >= 5 m over more than 10 % of the cell
FLAG_WATER = 1 << 3
FLAG_INSIDE = 1 << 4
FLAG_HANSEN_COVER_2000 = 1 << 5
LAND_USE_SHIFT = 6            # bits 6-7: land use code
LAND_USE_CODE = {LandUse.FOREST: 0, LandUse.PLANTATION: 1, LandUse.URBAN: 2, LandUse.AGRICULTURE: 3}

QUICKLOOK_COLOURS = {
    State.OUTSIDE: (40, 40, 44),
    State.AGREE_FOREST: (96, 160, 96),
    State.AGREE_NOT_FOREST: (12, 14, 18),
    State.ERASED_BY_USE: (226, 130, 110),
    State.COUNTED_BY_RULE: (150, 150, 120),
    State.FAO_FOREST_SATELLITE_NO_TREES: (110, 140, 200),
    State.SATELLITE_TREES_BELOW_THRESHOLDS: (200, 170, 70),
}
WATER_COLOUR = (36, 60, 92)
QUICKLOOK_SCALE = 4


def save_png(path: Path, array: np.ndarray, mode: str) -> None:
    Image.fromarray(array, mode).save(path, format="PNG", optimize=True)


def pack_cells(state, layers, loss_year, land_use) -> np.ndarray:
    """RGBA cell texture: R state, G flags and land use, B Hansen loss year (0 none, 1-23 = 2001-2023), A 255."""
    flags = np.zeros(state.shape, np.uint8)
    for key, bit in [("fao-forest", FLAG_FAO_FOREST), ("satellite-trees", FLAG_SATELLITE_TREES),
                     ("canopy-5m-over-10pct", FLAG_CANOPY), ("water", FLAG_WATER), ("inside", FLAG_INSIDE),
                     ("hansen-cover-2000", FLAG_HANSEN_COVER_2000)]:
        flags |= layers[key].astype(np.uint8) * bit
    flags |= np.where(layers["inside"], LAND_USE_CODE[land_use] << LAND_USE_SHIFT, 0).astype(np.uint8)
    return np.dstack([state.astype(np.uint8), flags, loss_year, np.full(state.shape, 255, np.uint8)])


def quicklook(state, water) -> Image.Image:
    rgb = np.zeros(state.shape + (3,), np.uint8)
    for k, c in QUICKLOOK_COLOURS.items():
        rgb[state == k] = c
    rgb[water & (state != State.OUTSIDE)] = WATER_COLOUR
    big = Image.fromarray(rgb, "RGB").resize((state.shape[1] * QUICKLOOK_SCALE, state.shape[0] * QUICKLOOK_SCALE), Image.NEAREST)
    present = [k for k in QUICKLOOK_COLOURS if k != State.OUTSIDE and (state == k).any()]
    row = 16
    canvas = Image.new("RGB", (max(big.width, 360), big.height + row * (len(present) + 2) + 8), (20, 20, 24))
    canvas.paste(big, (0, 0))
    draw = ImageDraw.Draw(canvas)
    y = big.height + 6
    for k in present:
        draw.rectangle([6, y + 2, 16, y + 12], fill=QUICKLOOK_COLOURS[k])
        draw.text((22, y), State.NAMES[k], fill=(230, 230, 230))
        y += row
    if water.any():
        draw.rectangle([6, y + 2, 16, y + 12], fill=WATER_COLOUR)
        draw.text((22, y), "Water (WorldCover)", fill=(230, 230, 230))
    return canvas


def write_outputs(site_dir: Path, state, layers, loss_year, worldcover_class, land_use, summary) -> None:
    site_dir.mkdir(parents=True, exist_ok=True)
    save_png(site_dir / "cells.png", pack_cells(state, layers, loss_year, land_use), "RGBA")
    for name, mask in layers.items():
        save_png(site_dir / f"layer-{name}.png", mask.astype(np.uint8) * 255, "L")
    save_png(site_dir / "worldcover-class.png", worldcover_class, "L")
    quicklook(state, layers["water"]).save(site_dir / "quicklook.png", format="PNG")
    (site_dir / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
