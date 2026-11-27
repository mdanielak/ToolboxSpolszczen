"""Znaki diakrytyczne wyjęte z fontu, który już je ma - w kroju projektanta.

Kolejność źródeł jest kolejnością jakości: najpierw akcent wycięty z gotowej
litery (``é`` minus ``e``) - to dokładnie ten kształt, który projektant
postawił nad literą. Potem samodzielny znak (``U+0301``, ``´``), potem
odpowiedniki (lustro ``` ` ```, kropka znad ``i``). Rysowanie od zera
(``synth``) to ostateczność.

CEDYLLA NIE JEST OGONKIEM: zawija się w lewo, ogonek w prawo.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass

import pathops

from . import geometry as g
from .profile import FontProfile


@dataclass(frozen=True)
class Donor:
    path: pathops.Path       # sam znak, we współrzędnych dawcy
    source: str              # opis do raportu, np. "z é"
    base: str | None = None  # litera, nad/pod którą stał (None = znak samodzielny)

    @property
    def box(self) -> g.Box:
        return g.bounds(self.path)


ACUTE_PAIRS_LOWER = (("ó", "o"), ("é", "e"), ("á", "a"), ("ú", "u"), ("ý", "y"),
                     ("ć", "c"), ("ń", "n"), ("ś", "s"), ("ź", "z"))
ACUTE_PAIRS_UPPER = (("Ó", "O"), ("É", "E"), ("Á", "A"), ("Ú", "U"), ("Ý", "Y"),
                     ("Ć", "C"), ("Ń", "N"), ("Ś", "S"), ("Ź", "Z"))
DOT_PAIRS_LOWER = (("ż", "z"), ("ė", "e"), ("ċ", "c"), ("ġ", "g"))
DOT_PAIRS_UPPER = (("Ż", "Z"), ("Ė", "E"), ("Ċ", "C"), ("Ġ", "G"), ("İ", "I"))
OGONEK_PAIRS = (("ą", "a"), ("ę", "e"), ("Ą", "A"), ("Ę", "E"),
                ("į", "i"), ("ų", "u"), ("Į", "I"), ("Ų", "U"))
STROKE_PAIRS = (("ł", "l"), ("Ł", "L"))


# --- kontrola, czy wycięty kawałek wygląda na swój znak ---------------------

def _sane_acute(box: g.Box, em: float) -> bool:
    return 0.04 * em < box.height < 0.40 * em and 0.03 * em < box.width < 0.45 * em


def _upright_bands(path: pathops.Path, slant: float):
    """Pasy (dół, środek, góra) i wyprostowana ramka po cofnięciu pochylenia."""
    box = g.bounds(path)
    if box is None:
        return None
    upright = g.sheared(path, -slant, box.cy) if slant else path
    ub = g.bounds(upright)
    if ub is None or ub.height <= 0 or ub.width <= 0:
        return None
    bot = g.band_box(upright, ub.y0 - 1, ub.y0 + ub.height * 0.35)
    mid = g.band_box(upright, ub.y0 + ub.height * 0.35, ub.y0 + ub.height * 0.65)
    top = g.band_box(upright, ub.y0 + ub.height * 0.65, ub.y1 + 1)
    if not (bot and mid and top):
        return None
    return ub, bot, mid, top


def _upright_slope(path: pathops.Path, slant: float) -> float | None:
    bands = _upright_bands(path, slant)
    if bands is None:
        return None
    ub, bot, _mid, top = bands
    return (top.cx - bot.cx) / ub.height


def _sane_acute_shape(path: pathops.Path, profile: FontProfile, upper: bool,
                      strict: bool = False) -> bool:
    """Walidator kształtu kreski: odrzuca przecinki, łezki i długie kreski CJK/display."""
    if len(g.contours(path)) != 1:
        return False
    box = g.bounds(path)
    if box is None:
        return False
    em = profile.upm
    if strict:
        if not (0.06 * em < box.height < 0.25 * em and 0.04 * em < box.width < 0.26 * em):
            return False
        limit_h = profile.cap_height * 0.35 if upper else profile.x_height * 0.46
    else:
        if not (0.05 * em < box.height < 0.28 * em and 0.04 * em < box.width < 0.28 * em):
            return False
        limit_h = profile.cap_height * 0.36 if upper else profile.x_height * 0.48
    if box.height >= limit_h:
        return False
    if profile.pixel_unit:
        bands = _upright_bands(path, profile.slant)
        return bands is not None and bands[3].cx >= bands[1].cx
    bands = _upright_bands(path, profile.slant)
    if bands is None:
        return False
    ub, bot, mid, top = bands
    slope = (top.cx - bot.cx) / ub.height
    curve = (mid.cx - (top.cx + bot.cx) / 2) / ub.height
    if slope < (0.18 if strict else 0.10) or slope > 1.25:
        return False
    if abs(curve) > (0.12 if strict else 0.16):
        return False
    if top.cx < mid.cx - ub.width * 0.04:
        return False
    if strict and bot.cx > mid.cx + ub.width * 0.04:
        return False
    return True


def _sane_dot(box: g.Box, em: float) -> bool:
    return (0.025 * em < box.width < 0.30 * em and 0.025 * em < box.height < 0.30 * em
            and 0.45 < box.width / box.height < 2.2)


def _sane_ogonek(box: g.Box, em: float) -> bool:
    return 0.06 * em < box.width < 0.45 * em and 0.06 * em < box.height < 0.40 * em


def _from_pairs(profile: FontProfile, pairs, pick: Callable[[pathops.Path, g.Box], pathops.Path],
                sane: Callable[[g.Box, float], bool], skip: set[str]) -> Iterator[Donor]:
    for composed, base in pairs:
        if composed in skip or not (profile.has(composed) and profile.has(base)):
            continue
        rest = g.difference(profile.path(composed), profile.path(base))
        mark = pick(rest, profile.box(base))
        box = g.bounds(mark)
        if box and sane(box, profile.upm):
            yield Donor(mark, f"z {composed}", base)


def _drop_micro_seams(path: pathops.Path, min_ratio: float = 0.05) -> pathops.Path:
    """Usuwa okruchy po różnicy konturów (<5% pola największego kawałka)."""
    parts = g.contours(path)
    if len(parts) <= 1:
        return path
    biggest = max(abs(p.area) for p in parts)
    if biggest <= 0:
        return path
    kept = [p for p in parts if abs(p.area) >= biggest * min_ratio]
    if len(kept) == len(parts):
        return path
    out = pathops.Path()
    for part in kept:
        out.addPath(part)
    return g.clean(out)


def _above(rest: pathops.Path, base: g.Box) -> pathops.Path:
    # tylko kawałki w całości nad literą - okruchy z różnic w samej literze odpadają
    return _drop_micro_seams(g.pieces(rest, lambda b: b.y0 > base.y1 - (base.height * 0.04)))


def _below(rest: pathops.Path, base: g.Box) -> pathops.Path:
    return _drop_micro_seams(g.pieces(rest, lambda b: b.y0 < base.y0 - base.height * 0.03))


def _standalone(profile: FontProfile, chars: str, sane) -> Iterator[Donor]:
    for char in chars:
        if profile.has(char):
            path = profile.path(char)
            box = g.bounds(path)
            if box and sane(box, profile.upm):
                yield Donor(path, f"z U+{ord(char):04X}")


# --- publiczne wyszukiwarki ---------------------------------------------------

def _acute_from_pairs(profile: FontProfile, pairs, skip: set[str], target_upper: bool) -> Iterator[Donor]:
    for composed, base in pairs:
        if composed in skip or not (profile.has(composed) and profile.has(base)):
            continue
        base_box = profile.box(base)
        rest = g.difference(profile.path(composed), profile.path(base))
        mark = _above(rest, base_box)
        mark_box = g.bounds(mark)
        # Odrzuć kolizyjne kreski nachodzące na literę bazową (zerowy/ujemny odstęp)
        if mark_box is None or mark_box.y0 <= base_box.y1:
            continue
        # Kreska ma pasować rozmiarem zarówno do dawcy, jak i do docelowej wielkości liter
        if _sane_acute_shape(mark, profile, upper=composed.isupper() and target_upper, strict=False):
            yield Donor(mark, f"z {composed}", base)


def acutes(profile: FontProfile, upper: bool, skip: set[str],
           allow_mirror_grave: bool = True) -> Iterator[Donor]:
    """Kreski od najlepszej: z tej samej wielkości liter, z drugiej, samodzielne."""
    same, other = ((ACUTE_PAIRS_UPPER, ACUTE_PAIRS_LOWER) if upper
                   else (ACUTE_PAIRS_LOWER, ACUTE_PAIRS_UPPER))
    yield from _acute_from_pairs(profile, same, skip, upper)
    yield from _acute_from_pairs(profile, other, skip, upper)
    for char in "́´ˊ":
        if profile.has(char):
            path = profile.path(char)
            if _sane_acute_shape(path, profile, upper=upper, strict=True):
                yield Donor(path, f"z U+{ord(char):04X}")
    if not allow_mirror_grave:
        return
    # lustro własnego grawisu ma kształt i grubość kroju - w kursywie najpierw prostujemy pochylenie
    for char in "̀`ˋ":
        if not profile.has(char):
            continue
        raw = profile.path(char)
        rb = g.bounds(raw)
        if rb is None:
            continue
        candidates = [g.mirrored_x(raw)]
        if abs(profile.slant) > 0.02 and not profile.pixel_unit:
            candidates.append(g.sheared(g.mirrored_x(g.sheared(raw, -profile.slant, rb.cy)),
                                        profile.slant, rb.cy))
        valid = []
        for cand in candidates:
            if _sane_acute_shape(cand, profile, upper=upper, strict=True):
                slope = _upright_slope(cand, profile.slant)
                if slope is not None:
                    valid.append((abs(slope - 0.50), cand))
        if valid:
            valid.sort(key=lambda item: item[0])
            yield Donor(valid[0][1], f"lustro U+{ord(char):04X}")


def dots(profile: FontProfile, upper: bool, skip: set[str]) -> Iterator[Donor]:
    same, other = (DOT_PAIRS_UPPER, DOT_PAIRS_LOWER) if upper else (DOT_PAIRS_LOWER, DOT_PAIRS_UPPER)
    yield from _from_pairs(profile, same, _above, _sane_dot, skip)
    if not upper:
        # kropka ż to w prawdziwych krojach kropka znad i (98 krojów: ten sam
        # rozmiar, ta sama wysokość) - dlatego idzie przed samodzielnym ˙
        yield from tittles(profile)
    yield from _standalone(profile, "̇˙", _sane_dot)
    if upper:
        yield from tittles(profile)
    yield from _from_pairs(profile, other, _above, _sane_dot, skip)
    if profile.has("."):
        path = profile.path(".")
        box = g.bounds(path)
        if box and _sane_dot(box, profile.upm):
            yield Donor(path, "z kropki .")


def tittles(profile: FontProfile) -> Iterator[Donor]:
    """Kropka znad ``i``/``j`` - tylko gdy jest osobnym konturem."""
    for char in "ij":
        if not profile.has(char):
            continue
        box = profile.box(char)
        top = g.pieces(profile.path(char), lambda b, box=box: b.y0 > box.y0 + box.height * 0.6)
        tbox = g.bounds(top)
        if tbox and _sane_dot(tbox, profile.upm) and len(g.contours(top)) == 1:
            yield Donor(top, f"kropka znad {char}", char)


def _ogonek_from_pairs(profile: FontProfile, pairs, skip: set[str],
                       target_upper: bool | None) -> Iterator[Donor]:
    em = profile.upm
    for composed, base in pairs:
        if composed in skip or not (profile.has(composed) and profile.has(base)):
            continue
        comp_path = profile.path(composed)
        base_path = profile.path(base)
        base_box = profile.box(base)
        # Odłączony ogonek u dawcy nie może być wzorem do składania kolejnych liter
        if len(g.contours(comp_path)) > len(g.contours(base_path)):
            continue
        try:
            rest = g.difference(comp_path, base_path)
            mark = _below(rest, base_box)
        except pathops.PathOpsError:
            continue
        parts = g.contours(mark)
        if len(parts) > 1:
            mark = max(parts, key=lambda p: abs(p.area))
        box = g.bounds(mark)
        if not (box and _sane_ogonek(box, em)):
            continue
        if box.y1 < base_box.y0 - 0.02 * em:
            continue
        if target_upper is False and composed.isupper() and not profile.all_caps and profile.cap_height > 0:
            ratio = profile.x_height / profile.cap_height
            if ratio < 0.85:
                try:
                    mark = g.clean(g.transformed(mark, ratio, 0, 0, ratio,
                                                 box.cx * (1 - ratio), box.y1 * (1 - ratio)))
                except pathops.PathOpsError:
                    continue
                box = g.bounds(mark)
                if not (box and _sane_ogonek(box, em)):
                    continue
            if box.height > 0.45 * profile.x_height:
                continue
        yield Donor(mark, f"z {composed}", base)


def ogoneks(profile: FontProfile, skip: set[str], upper: bool | None = None) -> Iterator[Donor]:
    """Ogonki od najlepszego: z tej samej wielkości liter, z drugiej, samodzielne.

    W części krojów ogonek pod wersalikiem jest większy niż pod minuskułą -
    dawca tej samej wielkości daje właściwy rozmiar.
    """
    pairs = OGONEK_PAIRS
    if upper is not None:
        pairs = (tuple(p for p in OGONEK_PAIRS if p[0].isupper() == upper)
                 + tuple(p for p in OGONEK_PAIRS if p[0].isupper() != upper))
    yield from _ogonek_from_pairs(profile, pairs, skip, upper)
    yield from _standalone(profile, "̨˛", _sane_ogonek)


def strokes(profile: FontProfile, skip: set[str]) -> Iterator[Donor]:
    """Kreska z drugiej wielkości litery (ł dla Ł i odwrotnie)."""
    def middle(rest: pathops.Path, base: g.Box) -> pathops.Path:
        return g.pieces(rest, lambda b: b.y0 > base.y0 + base.height * 0.1 and b.y1 < base.y1)

    def sane(box: g.Box, em: float) -> bool:
        return 0.08 * em < box.width < 0.6 * em and box.height < 0.4 * em

    yield from _from_pairs(profile, STROKE_PAIRS, middle, sane, skip)
