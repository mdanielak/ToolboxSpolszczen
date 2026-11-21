"""Wspólna logika pomiaru: co FontPL zrobił z literą wobec oryginału.

Korzystają z niej wszystkie narzędzia porównawcze, więc liczby w raporcie
benchmarku, podglądzie najgorszych przypadków i kontroli rastrowej opisują
dokładnie to samo:

* ``tools/benchmark.py`` - statystyki po wszystkich krojach,
* ``tools/show_cases.py`` - obraz najgorszych przypadków,
* ``tools/raster_check.py`` - niezależna kontrola miary (Pillow/FreeType).

Tryby cięcia fontu:

* ``ascii``   - same znaki ASCII, brak jakiegokolwiek akcentu (brak dawcy),
* ``latin1``  - do U+00FF, czyli z ``é``/``ó`` (są dawcy kreski),
* ``--zostaw-akcenty`` - Latin-1 **bez** ``ó``/``Ó``: wszystkie inne akcenty
  zostają w foncie jako dawcy, a ``ó`` musi zostać zbudowane z innego dawcy
  (np. z ``é``). Dopiero wtedy widać, jak dobrze FontPL przenosi kreskę
  z dawcy na nową literę.
"""

from __future__ import annotations

import io
import logging
from dataclasses import dataclass

from fontTools import subset
from fontTools.ttLib import TTFont

from . import geometry as g
from . import synth
from .corpus import family_style
from .fix import Options, fix_face
from .polish import ALL, BY_CHAR
from .profile import FontProfile

# subsetter ostrzega o każdej nieznanej tabeli (PCLT, FFTM...) - to szum
logging.getLogger("fontTools.subset").setLevel(logging.ERROR)

RANGES = {"ascii": range(0x20, 0x7F), "latin1": range(0x20, 0x100)}
# Litery z kreską, które w trybie "zostaw akcenty" mają zostać zbudowane
# z innego dawcy - inaczej korekta ustawienia kreski z dawcy jest niewidoczna.
ACUTE_FROM_DONOR = "óÓ"
_FAR = 1e6


def subset_codes(mode: str, keep_accents: bool = False) -> list[int]:
    """Kody znaków, które zostają w obciętej kopii fontu."""
    if keep_accents:
        return [c for c in range(0x20, 0x100) if chr(c) not in ACUTE_FROM_DONOR]
    return list(RANGES[mode])


def stripped(font: TTFont, mode: str, keep_accents: bool = False) -> TTFont:
    """Kopia fontu zcięta do wybranych znaków - brak polskich liter do odbudowy."""
    buf = io.BytesIO()
    font.save(buf)
    clone = TTFont(io.BytesIO(buf.getvalue()))
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.glyph_names = True
    opts.notdef_outline = True
    opts.name_IDs = ["*"]
    opts.drop_tables = []
    opts.hinting = True
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=subset_codes(mode, keep_accents))
    sub.subset(clone)
    out = io.BytesIO()
    clone.save(out)
    return TTFont(io.BytesIO(out.getvalue()))


@dataclass
class Case:
    """Jedna odbudowana litera wraz z pomiarem."""
    label: str          # "Rodzina Styl"
    char: str
    base: str
    style: str          # bezszeryfowy / szeryfowy / pochylony szeryfowy
    method: str         # font / bliźniak / rysowany
    source: str         # skąd znak, np. "kreska z é"
    iou_letter: float   # IoU całej litery
    iou_mark: float     # IoU samego znaku (surowsza miara)
    iou_band: float = 0.0  # IoU znaku w paśmie (gładka miara, do kalibracji)
    dx: float = 0.0     # przesunięcie znaku względem oryginału (‰ em)
    dy: float = 0.0
    width_ratio: float = 0.0
    height_ratio: float = 0.0
    advance_ok: bool = True
    ref_path: object = None   # pathops.Path - tylko gdy prosimy o ścieżki
    our_path: object = None

    @property
    def worst(self) -> float:
        return self.iou_mark


def style_of(profile: FontProfile) -> str:
    """Podział jak w raporcie benchmarku."""
    if abs(profile.slant) > synth.ITALIC_SLANT:
        return "pochyły"
    return "szeryfowy" if profile.serif else "bezszeryfowy"


def band_iou(drawn: object, real_mark: object) -> float:
    """IoU znaku w paśmie, w którym znak naprawdę leży.

    Odejmowanie litery bazowej od narysowanego znaku daje wynik **skokowy**:
    gdy narysowany ogonek wchodzi na literę, znika z niego cały kawałek, a
    wynik skacze o 0,1 przy zmianie parametru o 0,004 (dwa praktycznie
    identyczne modele dają 0,34 i 0,45). Kalibracja optymalizująca taką
    miarę goni szum.

    Dlatego mierzymy w paśmie: oba kształty przycinamy do pionowego zakresu
    prawdziwego znaku (z małym marginesem) i porównujemy bez odejmowania
    czegokolwiek. Wynik jest ciągły wobec parametrów modelu.
    """
    box = g.bounds(real_mark)
    if box is None:
        return 1.0
    margin = max(box.height * 0.05, 1.0)
    band = g.rect(-_FAR, box.y0 - margin, _FAR, box.y1 + margin)
    a = g.intersection(drawn, band)
    b = g.intersection(real_mark, band)
    total = g.area(g.union(a, b))
    if not total:
        return 1.0
    return g.area(g.intersection(a, b)) / total


def measure(ref: TTFont, mode: str = "ascii", chars: str = ALL,
            keep_accents: bool = False, keep_paths: bool = False) -> tuple[TTFont, list[Case]]:
    """Odbudowuje polskie litery w obciętej kopii i mierzy je wobec oryginału.

    Zwraca (font po odbudowie, lista przypadków).
    """
    test = stripped(ref, mode, keep_accents)
    result = fix_face(test, Options(chars=chars, twin_dirs=None))
    rp, tp = FontProfile(ref), FontProfile(test)
    label = " ".join(family_style(ref))
    style = style_of(rp)
    k = 1000 / rp.upm
    cases: list[Case] = []
    for built in result.built:
        ch, base = built.letter.char, built.letter.base
        real, base_path, ours = rp.path(ch), rp.path(base), tp.path(ch)
        real_mark = g.difference(real, base_path)
        our_mark = g.difference(ours, base_path)
        case = Case(label=label, char=ch, base=base, style=style,
                    method=built.method, source=built.source,
                    iou_letter=g.iou(ours, real), iou_mark=g.iou(our_mark, real_mark),
                    iou_band=band_iou(ours, real_mark),
                    advance_ok=rp.advance(rp.glyph_name(ch)) == tp.advance(tp.glyph_name(ch)))
        rb, ob = g.bounds(real_mark), g.bounds(our_mark)
        if rb and ob:
            case.dx = (ob.cx - rb.cx) * k
            case.dy = (ob.cy - rb.cy) * k
            case.width_ratio = ob.width / rb.width
            case.height_ratio = ob.height / rb.height
        if keep_paths:
            case.ref_path, case.our_path = real, ours
        cases.append(case)
    return test, cases


def base_of(char: str) -> str:
    return BY_CHAR[char].base
