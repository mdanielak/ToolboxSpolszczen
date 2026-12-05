"""Diagnoza: które polskie litery font naprawdę ma.

Sam kod w ``cmap`` niczego nie dowodzi. Fonty gier potrafią mapować ``ą``
na pusty glif, na ``.notdef`` albo wprost na ``a`` - dla gracza to brak
ogonka, a naiwne narzędzie uzna font za kompletny.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

from . import geometry as g
from .polish import BY_CHAR, LETTERS, Mark


class State(str, Enum):
    OK = "jest"
    MISSING = "brak"
    EMPTY = "pusty glif"
    NOTDEF = ".notdef"
    CLONE = "kopia litery bez znaku"
    BROKEN_OGONEK = "wadliwy ogonek"


@dataclass(frozen=True)
class GlyphStatus:
    char: str
    state: State
    glyph: str | None = None
    detail: str = ""

    @property
    def ok(self) -> bool:
        return self.state is State.OK


def _outline(glyph_set, name: str):
    pen = DecomposingRecordingPen(glyph_set)
    glyph_set[name].draw(pen)
    return [(op, tuple(args)) for op, args in pen.value]


def _ascii_outlines(font: TTFont) -> dict[str, tuple]:
    cmap = font.getBestCmap() or {}
    glyph_set = font.getGlyphSet()
    out = {}
    for code in range(0x21, 0x7F):
        name = cmap.get(code)
        if name and name in glyph_set:
            out[chr(code)] = (name, _outline(glyph_set, name))
    return out


def status(font: TTFont, char: str, _ascii: dict | None = None) -> GlyphStatus:
    cmap = font.getBestCmap() or {}
    name = cmap.get(ord(char))
    if name is None:
        return GlyphStatus(char, State.MISSING)
    glyph_set = font.getGlyphSet()
    if name not in glyph_set:
        return GlyphStatus(char, State.MISSING, name, "cmap wskazuje nieistniejący glif")
    if name == font.getGlyphOrder()[0] or name == ".notdef":
        return GlyphStatus(char, State.NOTDEF, name)
    outline = _outline(glyph_set, name)
    if not outline:
        return GlyphStatus(char, State.EMPTY, name)
    ascii_map = _ascii if _ascii is not None else _ascii_outlines(font)
    letter = BY_CHAR.get(char)
    # najpierw litera bazowa, potem reszta ASCII - przesunięte cmap to klasyk
    order = ([letter.base] if letter else []) + [c for c in ascii_map if not letter or c != letter.base]
    for other in order:
        if other not in ascii_map:
            continue
        other_name, other_outline = ascii_map[other]
        if other_name == name:
            return GlyphStatus(char, State.CLONE, name, f"ten sam glif co „{other}”")
        if other_outline == outline:
            return GlyphStatus(char, State.CLONE, name, f"wygląda jak „{other}”")
    if letter and letter.mark is Mark.OGONEK and letter.base in ascii_map:
        base_name = ascii_map[letter.base][0]
        bad = _check_ogonek(font, glyph_set, name, base_name)
        if bad:
            return GlyphStatus(char, State.BROKEN_OGONEK, name, bad)
    return GlyphStatus(char, State.OK, name)


def _descender_floor(font: TTFont, glyph_set) -> float | None:
    """Najniższy punkt g j p q y (None, gdy font ich nie ma lub nie schodzą poniżej linii pisma)."""
    cmap = font.getBestCmap() or {}
    boxes = [g.bounds(g.glyph_path(glyph_set, cmap[ord(c)])) for c in "gjpqy" if cmap.get(ord(c)) in glyph_set]
    floor = min((b.y0 for b in boxes if b is not None), default=None)
    return floor if floor is not None and floor < 0 else None


def _check_ogonek(font: TTFont, glyph_set, name: str, base_name: str) -> str | None:
    comp_path = g.glyph_path(glyph_set, name)
    base_path = g.glyph_path(glyph_set, base_name)
    comp_box = g.bounds(comp_path)
    base_box = g.bounds(base_path)
    if comp_box is None or base_box is None:
        return None
    upm = font["head"].unitsPerEm
    comp_contours = g.contours(comp_path)
    base_contours = g.contours(base_path)
    if len(comp_contours) > len(base_contours):
        for part in comp_contours:
            pbox = g.bounds(part)
            if pbox is not None and pbox.y1 < base_box.y0 - 0.005 * upm:
                return "odłączony ogonek"
    extra_drop = base_box.y0 - comp_box.y0
    # ogonki projektantów sięgają ~0,65 wysokości litery, ale nie schodzą wyraźnie niżej niż p/g
    deep = _descender_floor(font, glyph_set)
    hhea_descent = getattr(font.get("hhea"), "descent", 0) or 0
    below_descenders = deep is None or comp_box.y0 < min(deep, hhea_descent) - 0.08 * upm
    if base_box.height > 0 and extra_drop > 0.45 * base_box.height and below_descenders:
        return "przerośnięty ogonek"
    hhea = font.get("hhea")
    descent = getattr(hhea, "descent", 0) or 0
    if descent < 0 and comp_box.y0 < min(descent, -0.30 * upm) - 0.05 * upm and extra_drop > 0.35 * base_box.height:
        return "przerośnięty ogonek"
    return None


def report(font: TTFont, chars: str | None = None) -> list[GlyphStatus]:
    ascii_map = _ascii_outlines(font)
    return [status(font, c, ascii_map) for c in (chars or "".join(letter.char for letter in LETTERS))]
