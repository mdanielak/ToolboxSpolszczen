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

from .polish import BY_CHAR, LETTERS


class State(str, Enum):
    OK = "jest"
    MISSING = "brak"
    EMPTY = "pusty glif"
    NOTDEF = ".notdef"
    CLONE = "kopia litery bez znaku"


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
    return GlyphStatus(char, State.OK, name)


def report(font: TTFont, chars: str | None = None) -> list[GlyphStatus]:
    ascii_map = _ascii_outlines(font)
    return [status(font, c, ascii_map) for c in (chars or "".join(letter.char for letter in LETTERS))]
