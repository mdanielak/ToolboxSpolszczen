"""Znaki diakrytyczne wyjęte z fontu, który już je ma - w kroju projektanta.

Kolejność źródeł jest kolejnością jakości: najpierw akcent wycięty z gotowej
litery (``é`` minus ``e``) - to dokładnie ten kształt, który projektant
postawił nad literą. Potem samodzielny znak (``U+0301``, ``´``), potem
odpowiedniki (lustro ``` ` ```, kropka znad ``i``). Rysowanie od zera
(``synth``) to ostateczność.

CEDYLLA NIE JEST OGONKIEM: zawija się w lewo, ogonek w prawo.
"""

from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable, Iterator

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


def _above(rest: pathops.Path, base: g.Box) -> pathops.Path:
    # tylko kawałki w całości nad literą - okruchy z różnic w samej literze odpadają
    return g.pieces(rest, lambda b: b.y0 > base.y1 - (base.height * 0.04))


def _below(rest: pathops.Path, base: g.Box) -> pathops.Path:
    return g.pieces(rest, lambda b: b.y0 < base.y0 - base.height * 0.03)


def _standalone(profile: FontProfile, chars: str, sane) -> Iterator[Donor]:
    for char in chars:
        if profile.has(char):
            path = profile.path(char)
            box = g.bounds(path)
            if box and sane(box, profile.upm):
                yield Donor(path, f"z U+{ord(char):04X}")


# --- publiczne wyszukiwarki ---------------------------------------------------

def acutes(profile: FontProfile, upper: bool, skip: set[str]) -> Iterator[Donor]:
    """Kreski od najlepszej: z tej samej wielkości liter, z drugiej, samodzielne."""
    same, other = ((ACUTE_PAIRS_UPPER, ACUTE_PAIRS_LOWER) if upper
                   else (ACUTE_PAIRS_LOWER, ACUTE_PAIRS_UPPER))
    yield from _from_pairs(profile, same, _above, _sane_acute, skip)
    yield from _from_pairs(profile, other, _above, _sane_acute, skip)
    yield from _standalone(profile, "́´ˊ", _sane_acute)
    # lustro własnego grawisu ma kształt i grubość kroju - lepsze niż rysowana kreska
    for char in "̀`ˋ":
        if profile.has(char):
            path = g.mirrored_x(profile.path(char))
            box = g.bounds(path)
            if box and _sane_acute(box, profile.upm):
                yield Donor(path, f"lustro U+{ord(char):04X}")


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


def ogoneks(profile: FontProfile, skip: set[str], upper: bool | None = None) -> Iterator[Donor]:
    """Ogonki od najlepszego: z tej samej wielkości liter, z drugiej, samodzielne.

    W części krojów ogonek pod wersalikiem jest większy niż pod minuskułą -
    dawca tej samej wielkości daje właściwy rozmiar.
    """
    pairs = OGONEK_PAIRS
    if upper is not None:
        pairs = (tuple(p for p in OGONEK_PAIRS if p[0].isupper() == upper)
                 + tuple(p for p in OGONEK_PAIRS if p[0].isupper() != upper))
    yield from _from_pairs(profile, pairs, _below, _sane_ogonek, skip)
    yield from _standalone(profile, "̨˛", _sane_ogonek)


def strokes(profile: FontProfile, skip: set[str]) -> Iterator[Donor]:
    """Kreska z drugiej wielkości litery (ł dla Ł i odwrotnie)."""
    def middle(rest: pathops.Path, base: g.Box) -> pathops.Path:
        return g.pieces(rest, lambda b: b.y0 > base.y0 + base.height * 0.1 and b.y1 < base.y1)

    def sane(box: g.Box, em: float) -> bool:
        return 0.08 * em < box.width < 0.6 * em and box.height < 0.4 * em

    yield from _from_pairs(profile, STROKE_PAIRS, middle, sane, skip)
