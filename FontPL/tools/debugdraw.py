"""Rysowanie ścieżek pathops do PNG - podgląd dla narzędzi deweloperskich.

``draw(cells, out)``: każda komórka to (podpis, [(ścieżka, (r, g, b, alfa)), ...]),
warstwy kładzione po kolei; oś Y w górę, linia bazowa zaznaczona na niebiesko.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl.geometry import polygons  # noqa: E402

GRID = (220, 220, 220)
BASELINE = (170, 200, 255)
LABEL = (90, 90, 90)


def _mask(path, cell: int, box, scale: float) -> np.ndarray:
    """Maska ścieżki (even-odd, więc dziury zostają dziurami)."""
    x0, _, _, y1 = box
    acc = np.zeros((cell, cell), dtype=bool)
    for poly in polygons(path):
        layer = Image.new("1", (cell, cell), 0)
        ImageDraw.Draw(layer).polygon([((x - x0) * scale, (y1 - y) * scale) for x, y in poly], fill=1)
        acc ^= np.array(layer)
    return acc


def draw(cells, out, cell: int = 260, upm_box=(-300, -450, 1300, 1150), cols: int = 8) -> None:
    rows = (len(cells) + cols - 1) // cols
    img = Image.new("RGB", (cols * cell, rows * cell), "white")
    x0, y0, x1, y1 = upm_box
    scale = cell / max(x1 - x0, y1 - y0)
    for i, (label, layers) in enumerate(cells):
        ox, oy = (i % cols) * cell, (i // cols) * cell
        for path, color in layers:
            alpha = (_mask(path, cell, upm_box, scale) * int(color[3])).astype("uint8")
            img.paste(color[:3], (ox, oy), Image.fromarray(alpha))
        d = ImageDraw.Draw(img)
        d.text((ox + 3, oy + 3), label, fill=LABEL)
        d.line((ox, oy + y1 * scale, ox + cell, oy + y1 * scale), fill=BASELINE)
        d.rectangle((ox, oy, ox + cell - 1, oy + cell - 1), outline=GRID)
    img.save(out)
