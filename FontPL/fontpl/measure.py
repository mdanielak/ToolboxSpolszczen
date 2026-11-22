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

import numpy as np
from fontTools import subset
from fontTools.ttLib import TTFont

from . import coverage as cov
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
    style: str          # bezszeryfowy / szeryfowy / szeryfowy pochyły (jak wiaderka modeli)
    method: str         # font / bliźniak / rysowany
    source: str         # skąd znak, np. "kreska z é"
    iou_letter: float   # IoU całej litery
    iou_mark: float     # IoU samego znaku (litera minus litera bazowa projektanta)
    iou_band: float = 0.0  # IoU całych liter w pasie, w którym leży znak
    dx: float = 0.0     # przesunięcie środka masy znaku względem oryginału (‰ em)
    dy: float = 0.0
    width_ratio: float = 0.0
    height_ratio: float = 0.0
    advance_ok: bool = True
    ref_path: object = None   # pathops.Path - tylko gdy prosimy o ścieżki
    our_path: object = None

    @property
    def worst(self) -> float:
        return self.iou_mark


STYLE_LABELS = {"sans": "bezszeryfowy", "serif": "szeryfowy", "italic": "szeryfowy pochyły"}


def style_of(profile: FontProfile) -> str:
    """Podział raportu = podział modeli (``synth.style_bucket``)."""
    return STYLE_LABELS[synth.style_bucket(profile)]


@dataclass(frozen=True)
class Scores:
    letter: float
    mark: float
    band: float
    dx: float = 0.0
    dy: float = 0.0
    width_ratio: float = 0.0
    height_ratio: float = 0.0


def compare(real: np.ndarray, base: np.ndarray, ours: np.ndarray, upm: float,
            res: int = cov.RES) -> Scores:
    """Pomiar litery FontPL wobec litery projektanta - na pokryciu, bez booleanów.

    ``real``, ``base``, ``ours`` to odcinki konturów (``coverage.glyph_edges``):
    litera projektanta, jego litera bazowa i litera FontPL. Znak to
    ``litera - litera bazowa projektanta`` po obu stronach, więc obie strony
    odejmują to samo, a wspólne krawędzie znoszą się liczbowo.

    Trzy miary:

    * ``letter`` - IoU całych liter,
    * ``mark`` - IoU samych znaków (surowa miara znaku),
    * ``band`` - IoU całych liter w pasie wierszy, w którym leży prawdziwy znak
      (margines 5% jego wysokości). Symetryczna: po obu stronach jest
      i znak, i ta część litery bazowej, która wpada w pas.
    """
    step = upm / res
    grid = cov.Grid.around([cov.edges_box(e) for e in (real, base, ours)], step, 2 * step)
    c_real, c_base, c_ours = (cov.coverage(e, grid) for e in (real, base, ours))
    m_real, m_ours = cov.minus(c_real, c_base), cov.minus(c_ours, c_base)
    letter, mark = cov.iou(c_ours, c_real), cov.iou(m_ours, m_real)
    rows = cov.mass_rows(m_real)
    if rows is None:
        return Scores(letter, mark, letter)
    margin = max(1, int(round((rows[1] - rows[0]) * 0.05)))
    r0, r1 = max(0, rows[0] - margin), rows[1] + margin
    band = cov.iou(c_ours[r0:r1], c_real[r0:r1])
    k = 1000 / res  # piksel -> promile em
    a, b = cov.centroid(m_ours), cov.centroid(m_real)
    if a is None or b is None:
        return Scores(letter, mark, band)
    wr, wo = cov.extent(m_real, 0), cov.extent(m_ours, 0)
    hr, ho = cov.extent(m_real, 1), cov.extent(m_ours, 1)
    return Scores(letter, mark, band, (a[0] - b[0]) * k, (a[1] - b[1]) * k,
                  wo / wr if wr else 0.0, ho / hr if hr else 0.0)


def measure(ref: TTFont, mode: str = "ascii", chars: str = ALL,
            keep_accents: bool = False, keep_paths: bool = False) -> tuple[TTFont, list[Case]]:
    """Odbudowuje polskie litery w obciętej kopii i mierzy je wobec oryginału.

    Zwraca (font po odbudowie, lista przypadków).
    """
    test = stripped(ref, mode, keep_accents)
    result = fix_face(test, Options(chars=chars, twin_dirs=None))
    rp, tp = FontProfile(ref), FontProfile(test)
    rg, tg = ref.getGlyphSet(), test.getGlyphSet()
    label = " ".join(family_style(ref))
    style = style_of(rp)
    cases: list[Case] = []
    for built in result.built:
        ch, base = built.letter.char, built.letter.base
        s = compare(cov.glyph_edges(rg, rp.glyph_name(ch)), cov.glyph_edges(rg, rp.glyph_name(base)),
                    cov.glyph_edges(tg, tp.glyph_name(ch)), rp.upm)
        case = Case(label=label, char=ch, base=base, style=style,
                    method=built.method, source=built.source,
                    iou_letter=s.letter, iou_mark=s.mark, iou_band=s.band,
                    dx=s.dx, dy=s.dy, width_ratio=s.width_ratio, height_ratio=s.height_ratio,
                    advance_ok=rp.advance(rp.glyph_name(ch)) == tp.advance(tp.glyph_name(ch)))
        if keep_paths:
            case.ref_path, case.our_path = rp.path(ch), tp.path(ch)
        cases.append(case)
    return test, cases


class MarkTarget:
    """Prawdziwy znak przygotowany do tysięcy porównań (kalibracja modeli).

    Porównujemy ``(litera bazowa + narysowany znak) - litera bazowa`` z
    ``litera projektanta - litera bazowa``: ta sama definicja znaku, co
    ``compare().mark``, ale liczona tylko w pasie wierszy wokół znaku
    (``margin_em`` w górę i w dół) i w niższej rozdzielczości. Część
    narysowanego znaku schowana w literze nie jest ani nagradzana, ani karana -
    tak jak u projektanta. Miara jest ciągła wobec parametrów modelu.
    """

    def __init__(self, real: np.ndarray, base: np.ndarray, upm: float, res: int = 500,
                 margin_em: float = 0.15):
        step = upm / res
        full = cov.Grid.around([cov.edges_box(real), cov.edges_box(base)], step, upm * margin_em)
        c_base = cov.coverage(base, full)
        rows = cov.mass_rows(cov.minus(cov.coverage(real, full), c_base))
        lo, hi = (rows if rows else (0, full.height))
        y0 = full.y0 + lo * step - upm * margin_em
        y1 = full.y0 + hi * step + upm * margin_em
        self.grid = full.rows(y0, y1)
        top = self.grid.y0 + self.grid.height * step
        keep = (np.maximum(base[:, 1], base[:, 3]) >= self.grid.y0) & \
               (np.minimum(base[:, 1], base[:, 3]) <= top)
        self.base_edges = base[keep]
        self.base = cov.coverage(self.base_edges, self.grid)
        self.mark = cov.minus(cov.coverage(real, self.grid), self.base)

    def score(self, drawn) -> float:
        """IoU znaku dla narysowanego kształtu (``pathops.Path``, bez litery bazowej)."""
        edges = np.vstack([self.base_edges, cov.path_edges(drawn)])
        return cov.iou(cov.minus(cov.coverage(edges, self.grid), self.base), self.mark)


def base_of(char: str) -> str:
    return BY_CHAR[char].base
