"""Pomiary kroju, z których korzystają wszystkie dorabiane znaki.

Liczymy je raz na font. Wszystko jest mierzone na konturach, nie brane
z tabel nagłówkowych - ``OS/2.sxHeight`` czy ``post.italicAngle`` bywają
w fontach gier puste albo zwyczajnie błędne.
"""

from __future__ import annotations

import math
import statistics
from functools import cached_property
from math import gcd

import pathops
from fontTools.ttLib import TTFont

from . import geometry as g


class FontProfile:
    def __init__(self, font: TTFont):
        self.font = font
        self.upm: int = font["head"].unitsPerEm
        self.glyph_set = font.getGlyphSet()
        self.cmap: dict[int, str] = dict(font.getBestCmap() or {})
        self._paths: dict[str, pathops.Path] = {}

    # --- dostęp do glifów ---------------------------------------------------

    def glyph_name(self, char: str) -> str | None:
        name = self.cmap.get(ord(char))
        return name if name in self.glyph_set else None

    def has(self, char: str) -> bool:
        return self.glyph_name(char) is not None and self.box(char) is not None

    def path_of(self, glyph_name: str) -> pathops.Path:
        if glyph_name not in self._paths:
            self._paths[glyph_name] = g.glyph_path(self.glyph_set, glyph_name)
        return self._paths[glyph_name]

    def path(self, char: str) -> pathops.Path:
        name = self.glyph_name(char)
        return self.path_of(name) if name else pathops.Path()

    def box(self, char: str) -> g.Box | None:
        return g.bounds(self.path(char))

    def advance(self, glyph_name: str) -> int:
        return self.font["hmtx"][glyph_name][0]

    # --- metryki kroju --------------------------------------------------------

    def _top(self, chars: str, fallback: float) -> float:
        for char in chars:
            box = self.box(char)
            if box:
                return box.y1
        return fallback

    @cached_property
    def x_height(self) -> float:
        os2 = self.font.get("OS/2")
        header = getattr(os2, "sxHeight", 0) or 0
        return self._top("xzvwu", header or self.upm * 0.5)

    @cached_property
    def cap_height(self) -> float:
        os2 = self.font.get("OS/2")
        header = getattr(os2, "sCapHeight", 0) or 0
        return self._top("HIEFTZ", header or self.upm * 0.7)

    @cached_property
    def all_caps(self) -> bool:
        """Font bez prawdziwych małych liter (kapitaliki pełnej wysokości lub cmap a==A)."""
        pairs = [(c, c.upper()) for c in "aensczlo" if self.has(c) and self.has(c.upper())]
        if not pairs:
            return False
        if sum(1 for lo, hi in pairs if self.glyph_name(lo) == self.glyph_name(hi)) >= len(pairs) / 2:
            return True
        if self.cap_height <= 0 or self.x_height / self.cap_height < 0.92:
            return False
        same_h = sum(1 for lo, hi in pairs
                     if self.box(hi) and self.box(lo)
                     and self.box(hi).height > 0
                     and self.box(lo).height / self.box(hi).height >= 0.92)
        return same_h >= len(pairs) / 2

    @cached_property
    def slant(self) -> float:
        """Pochylenie kursywy jako dx/dy, zmierzone jako mediana z lasek ``lIHFE``.

        ``post.italicAngle`` jest tylko podpowiedzią: fonty "oblique" z gier
        często mają tam 0, a niektóre mają kąt, którego kontury nie mają.
        """
        angle = getattr(self.font.get("post"), "italicAngle", 0) or 0
        slopes = []
        for char in "lIHFE":
            path, box = self.path(char), self.box(char)
            if not box or box.height <= 0:
                continue
            lo, hi = box.y0 + box.height * 0.25, box.y0 + box.height * 0.75
            a, b = g.h_spans(path, lo), g.h_spans(path, hi)
            if not a or not b:
                continue
            wa, wb = a[0][1] - a[0][0], b[0][1] - b[0][0]
            if wa <= 0 or wb <= 0 or max(wa, wb) > 2.0 * min(wa, wb):
                continue
            ca, cb = (a[0][0] + a[0][1]) / 2, (b[0][0] + b[0][1]) / 2
            slopes.append((cb - ca) / (hi - lo))
        if slopes:
            # pierwsza laska (l, potem I, H) jak dotąd - mediana kapitalików psuje kursywy
            # pisane (Z003: ozdobne I/H/F/E leżą w drugą stronę). Gdy pozostałe laski tworzą
            # spójną grupę, odrzucamy odstające l (np. zawinięte w grach: 7684).
            measured = slopes[0]
            if len(slopes) >= 3:
                rest = slopes[1:]
                if max(rest) - min(rest) <= 0.08 and abs(measured - statistics.median(rest)) > 0.10:
                    measured = statistics.median(rest)
            if angle == 0 and len(slopes) >= 2 and max(slopes) > 0.05 and min(slopes) < -0.05:
                rest = statistics.median(slopes[1:])
                if rest * measured < 0:
                    return 0.0
            return measured if abs(measured) > 0.02 else 0.0
        return -math.tan(math.radians(angle))

    def _stem(self, chars: str, at: float) -> float | None:
        for char in chars:
            path, box = self.path(char), self.box(char)
            if not box:
                continue
            spans = g.h_spans(path, box.y0 + box.height * at)
            if spans:
                # w kursywie przekrój poziomy jest szerszy od laski o pochylenie
                return (spans[0][1] - spans[0][0]) / math.sqrt(1 + self.slant ** 2)
        return None

    @cached_property
    def stem(self) -> float:
        """Grubość pionowej laski minuskuły (``l``, ``i``, ``n``)."""
        return self._stem("lin", 0.5) or self.upm * 0.09

    @cached_property
    def cap_stem(self) -> float:
        return self._stem("IHL", 0.6) or self.stem * 1.08

    @cached_property
    def serif(self) -> bool:
        """Krój szeryfowy: litera ma u dołu stopę wyraźnie szerszą od laski.

        Sprawdzamy ``T``: w kroju szeryfowym ma szeroką stopę, w bezszeryfowym
        u dołu jest wąska jak w środku. Nie ``l``/``I`` - w krojach mono mają
        one płytową stopkę także bez szeryfów. Nie ``n`` - w kursywie szeryf
        jest skośny i poziomy przekrój nie łapie jego szerokości (wtedy
        decyduje ``T``).
        """
        for char in ("T", "n"):
            path, box = self.path(char), self.box(char)
            if not box or box.height <= 0:
                continue
            mid = self._span_width(path, box, 0.5)
            if not mid:
                continue
            for frac in (0.02, 0.06):
                foot = self._span_width(path, box, frac)
                if foot and foot > 1.5 * mid:
                    return True
        return False

    @staticmethod
    def _span_width(path, box: g.Box, at: float) -> float:
        """Szerokość lewego kawałka tuszu na danej wysokości (0 = brak)."""
        spans = g.h_spans(path, box.y0 + box.height * at)
        return (spans[0][1] - spans[0][0]) if spans else 0.0

    @cached_property
    def bar(self) -> float:
        """Grubość poziomej belki (poprzeczka ``H``) - wzór dla kreski w ``ł``.

        W 98 krojach z prawdziwym ``ł`` kreska jest grubości tej belki
        (mediana 1,03-1,05), a nie laski: w krojach kontrastowych to duża różnica.
        Mierzymy w kilku miejscach i bierzemy medianę - pojedynczy przekrój
        trafia czasem w okruch konturu (np. łączenie belki z laską).
        """
        box = self.box("H")
        found = []
        if box:
            for frac in (0.35, 0.45, 0.5, 0.55, 0.65):
                x = box.x0 + box.width * frac
                inner = [s for s in g.v_spans(self.path("H"), x)
                         if s[0] > box.y0 + box.height * 0.15 and s[1] < box.y1 - box.height * 0.15]
                if inner:
                    found.append(max(b - a for a, b in inner))
        if found:
            found.sort()
            bar = found[len(found) // 2]
            # belka cieńsza niż 1/4 laski to raczej błąd pomiaru niż krój
            return max(bar, self.cap_stem * 0.25)
        return self.stem * 0.85

    @cached_property
    def pixel_unit(self) -> int | None:
        """Rozmiar "piksela", jeśli to font pikselowy (same odcinki na siatce)."""
        coords: list[int] = []
        for char in "aeoHlnsz":
            name = self.glyph_name(char)
            if not name:
                continue
            path = self.path_of(name)
            for verb, pts in path.segments:
                if verb in ("qCurveTo", "curveTo"):
                    return None
                for x, y in pts:
                    if x != int(x) or y != int(y):
                        return None
                    coords.extend((int(x), int(y)))
        if len(coords) < 16:
            return None
        unit = 0
        for value in coords:
            unit = gcd(unit, value)
        return unit if unit >= self.upm / 64 else None
