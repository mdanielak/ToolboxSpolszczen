"""Miara rastrowa (Pillow/FreeType) - niezależna kontrola miary wektorowej.

Miara wektorowa (IoU konturów) liczy się na geometrii boolowskiej, która
bywa zawodna - w ``skia-pathops`` wynik ``union`` potrafił rozjechać się o
rzędy wielkości i zabijał wynik. Miara rastrowa idzie inną drogą: FreeType
rasteryzuje glif do maski bitowej, a wynik to zliczenie wspólnych i różnych
pikseli. Nie ma tu geometrii boolowskiej, więc rozjazd obu miar oznacza
problem w jednej z nich, a nie w "prawdziwości" którejkolwiek.

Rysujemy oba fonty w tej samej ramce, tym samym pędzlem (pozycja wyjścia
znaku), więc glify wyrównują się jak w grze. Sam znak wycinamy z maski
całej litery, odejmując maskę litery bazowej - tak samo jak w mierze
wektorowej (``difference``), tylko na pikselach zamiast na konturach.
"""

from __future__ import annotations

import io

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

DEFAULT_SIZE = 96   # pikseli na em


def font_bytes(font: TTFont) -> bytes:
    """Font gotowy do wczytania przez FreeType."""
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


def render_mask(data: bytes, char: str, size: int = DEFAULT_SIZE) -> np.ndarray:
    """Maska bitowa glifu (True = tusz) w stałej ramce.

    Ramka jest zawsze ta sama, a glif rysowany od tego samego miejsca
    (pióro) - dzięki temu dwa fonty wyrównują się jak w grze.

    Glif kotwimy do **linii bazowej** (``anchor="ls"``), a nie do wierzchu
    ramki. Bez tego ogonek i inne znaki schodzące poniżej linii bazowej
    wypadałyby poza ramkę - i ``ą`` renderowałoby się tak samo jak ``a``.
    """
    font = ImageFont.truetype(io.BytesIO(data), size)
    frame = size * 4
    img = Image.new("L", (frame, frame), 0)
    ImageDraw.Draw(img).text((size, size * 2), char, font=font, fill=255,
                             anchor="ls")
    return np.array(img) > 127


def mark_mask(data: bytes, char: str, base: str, size: int = DEFAULT_SIZE,
              base_mask: np.ndarray | None = None) -> np.ndarray:
    """Maska samego znaku: litera minus litera bazowa.

    ``base_mask`` pozwala odjąć maskę litery bazowej z **innego** fontu -
    tak robi miara wektorowa (od obu kształtów odejmuje tę samą literę
    bazową oryginału), więc obie miary porównują to samo.
    """
    full = render_mask(data, char, size)
    below = base_mask if base_mask is not None else render_mask(data, base, size)
    return full & ~below


def raster_iou(a: np.ndarray, b: np.ndarray) -> float:
    """IoU dwóch masek bitowych."""
    union = int(np.count_nonzero(a | b))
    if not union:
        return 1.0
    return float(np.count_nonzero(a & b) / union)
