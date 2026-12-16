"""Znaki diakrytyczne rysowane od zera - gdy font nie ma żadnego dawcy.

Stałe nie są zgadywane: zostały dopasowane (``tools/calibrate.py``) do
krojów z prawdziwymi polskimi znakami tak, by kształt i położenie
syntetycznego znaku jak najlepiej pokrywały się z narysowanym przez
projektanta (miara: IoU konturów). Osobne modele dla krojów bezszeryfowych,
szeryfowych i pochyłych (kursywa/oblique). Długości są w em, grubości względem
laski albo belki kroju.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import pathops

from . import geometry as g
from .profile import FontProfile

# pochylenie (dx/dy), od którego krój traktujemy jako kursywę/oblique
ITALIC_SLANT = 0.05


# --- ogonek -----------------------------------------------------------------

@dataclass(frozen=True)
class OgonekModel:
    # zaczep: środek nasady = prawy koniec stopy litery - k * laska
    # (ujemne k: na prawo od stopy - w kursywie ogonek wyrasta z zawinięcia)
    attach_a: float = 0.805
    attach_e: float = 0.349
    attach_A: float = 0.728
    attach_E: float = 0.717
    # oś haczyka (em): w dół i w lewo, potem czubkiem w prawo
    bulge: float = 0.050    # wybrzuszenie w lewo w 1/3 drogi
    bend: float = 0.090     # na jakiej głębokości jest to wybrzuszenie
    bottom_x: float = 0.010  # przesunięcie dna względem nasady (+ w lewo)
    depth: float = 0.185    # głębokość dna
    tip_x: float = 0.110    # czubek: w prawo od nasady
    tip_rise: float = 0.42  # czubek: na jakiej części głębokości
    # grubość
    root: float = 0.80      # nasada (× laska)
    tip: float = 0.50       # czubek (× nasada)
    swell: float = 0.10     # pogrubienie w łuku (× nasada)
    # skala całości względem wysokości x (0 = stała w em)
    size_by_xheight: float = 0.0
    merge: float = 0.025    # ile nasada wchodzi w literę (em)

    def attach_k(self, base: str) -> float:
        return {"a": self.attach_a, "e": self.attach_e,
                "A": self.attach_A, "E": self.attach_E}.get(base, self.attach_a)


# kroje bezszeryfowe (proste i pochylone): 48 krojów, IoU w paśmie 0,634
# (tools/calibrate.py --model ogonek --style sans)
OGONEK = OgonekModel(attach_a=0.744, attach_e=0.307, attach_A=0.480, attach_E=0.599,
                     bulge=0.161, bend=0.192, bottom_x=0.002, depth=0.184, tip_x=0.072,
                     tip_rise=0.966, root=0.641, tip=1.223, swell=0.065, size_by_xheight=-0.002)
# kroje szeryfowe proste: 25 krojów, IoU w paśmie 0,398 (--style serif) - zaczep przy szeryfie
OGONEK_SERIF = OgonekModel(attach_a=0.742, attach_e=0.150, attach_A=0.765, attach_E=0.466,
                           bulge=0.184, bend=0.143, bottom_x=0.003, depth=0.209, tip_x=0.021,
                           tip_rise=0.450, root=0.678, tip=1.918, swell=0.088, size_by_xheight=-0.006)
# kroje szeryfowe pochylone (kursywa typograficzna): 25 krojów, IoU w paśmie 0,406
# (--style italic). Osobny model, bo tam ogonek bywa hakiem wyrastającym
# z zawinięcia, a nie pochyloną prostą kreską.
OGONEK_ITALIC = OgonekModel(attach_a=0.898, attach_e=0.299, attach_A=0.708, attach_E=0.432,
                             bulge=0.163, bend=0.155, bottom_x=0.003, depth=0.200, tip_x=0.027,
                             tip_rise=0.471, root=0.929, tip=1.673, swell=0.033, size_by_xheight=-0.005)
# cienkie kroje odręczne / bezszeryfowe (stem < 0.055 * upm): zwarty ogonek bez pogrubionego czubka
OGONEK_THIN = OgonekModel(attach_a=0.650, attach_e=0.350, attach_A=0.550, attach_E=0.550,
                          bulge=0.075, bend=0.095, bottom_x=0.010, depth=0.145, tip_x=0.085,
                          tip_rise=0.450, root=0.880, tip=0.800, swell=0.040, size_by_xheight=0.0,
                          merge=0.030)
_STEPS = 32


def is_italic(profile: FontProfile) -> bool:
    return abs(profile.slant) > ITALIC_SLANT


def style_bucket(profile: FontProfile) -> str:
    """Wiaderko modelu: ``sans`` / ``serif`` / ``italic``.

    Szeryfowość decyduje, pochylenie tylko przechyla: pochylony bezszeryfowy
    (oblique) to wciąż ``sans``. Osobne wiaderko ma tylko pochylony szeryfowy
    (kursywa typograficzna) - tam ogonek bywa hakiem wyrastającym z zawinięcia.
    Ten sam podział stosują kalibracja i raport benchmarku.
    """
    if profile.serif:
        return "italic" if is_italic(profile) else "serif"
    return "sans"


def ogonek_model(profile: FontProfile) -> OgonekModel:
    """Model ogonka wg wiaderka stylu (``style_bucket``)."""
    bucket = style_bucket(profile)
    if bucket == "sans" and (profile.stem / profile.upm) < 0.055:
        return OGONEK_THIN
    return {"sans": OGONEK, "serif": OGONEK_SERIF, "italic": OGONEK_ITALIC}[bucket]


def foot(profile: FontProfile, base: str) -> tuple[float, float, float]:
    """Prawa stopa litery: (lewy, prawy koniec, wysokość pomiaru)."""
    path, box = profile.path(base), profile.box(base)
    y0 = box.y0 + max(box.height * 0.04, profile.upm * 0.012)
    spans0 = g.h_spans(path, y0)
    if spans0 and spans0[-1][1] >= box.cx:
        return spans0[-1][0], spans0[-1][1], y0
    # W pismach odręcznych prawa noga bywa wyżej niż lewy brzuszek: skanuj dolne 18%
    max_y = box.y0 + box.height * 0.18
    for i in range(1, 9):
        y = y0 + (max_y - y0) * i / 8
        spans = g.h_spans(path, y)
        right_spans = [s for s in spans if s[1] >= box.cx]
        if right_spans:
            return right_spans[-1][0], right_spans[-1][1], y
    left, right = (spans0 or [(box.x0, box.x1)])[-1]
    return left, right, y0


def ogonek_root(profile: FontProfile, base: str,
                model: OgonekModel | None = None) -> tuple[float, float]:
    """Punkt nasady ogonka: (x, dolna krawędź litery w tym miejscu)."""
    model = model or ogonek_model(profile)
    left, right, _ = foot(profile, base)
    box = profile.box(base)
    upper = base.isupper() or profile.all_caps
    stem = profile.cap_stem if upper else profile.stem
    x = right - model.attach_k(base.upper() if profile.all_caps else base) * stem
    # nie dalej niż do prawej krawędzi tuszu litery: ogonek musi z czegoś wyrastać
    x = min(max(x, left + min(stem, right - left) * 0.5), max(right, box.x1 - stem * 0.25))
    below = g.v_spans(profile.path(base), x)
    y = below[0][0] if below else box.y0
    return x, y


def ogonek_axis(model: OgonekModel, scale: float, root: tuple[float, float]):
    rx, ry = root
    p0 = (rx, ry + model.merge * scale)
    p1 = (rx - model.bulge * scale, ry - model.bend * scale)
    p2 = (rx - model.bottom_x * scale, ry - model.depth * scale)
    p3 = (rx + model.tip_x * scale, ry - model.depth * model.tip_rise * scale)
    return g.cubic_points(p0, p1, p2, p3, _STEPS)


def ogonek(profile: FontProfile, base: str, model: OgonekModel | None = None, *,
           root: tuple[float, float] | None = None) -> pathops.Path:
    """Ogonek pod literą ``base``, już na swoim miejscu (bez scalenia z literą)."""
    model = model or ogonek_model(profile)
    em = profile.upm
    scale = em * (profile.x_height / (em * 0.5)) ** model.size_by_xheight
    upper = base.isupper() or profile.all_caps
    base_box = profile.box(base)
    if not upper and base_box is not None:
        ref_h = min(profile.x_height, base_box.height)
        if ref_h < 0.44 * em and model.depth > 0:
            scale = min(scale, ref_h * (0.28 / model.depth))
    root = root or ogonek_root(profile, base, model)
    axis = ogonek_axis(model, scale, root)
    stem = profile.cap_stem if upper else profile.stem
    min_thick = min(em * 0.03, max(stem * 0.80, em * 0.014))
    t0 = min(max(stem * model.root, min_thick), em * 0.11)
    widths = []
    for i in range(len(axis)):
        t = i / (len(axis) - 1)
        linear = t0 * (1 - t * (1 - model.tip))
        widths.append(linear + t0 * model.swell * math.sin(math.pi * t))
    shape = g.stroke_along(axis, widths)
    if profile.slant:
        shape = g.sheared(shape, profile.slant, root[1])
    return shape


# --- przekreślenie ł / Ł --------------------------------------------------------

@dataclass(frozen=True)
class StrokeModel:
    center: float = 0.524      # środek kreski na tej części wysokości litery
    center_upper: float = 0.49
    slope: float = 0.638        # nachylenie osi (dy/dx)
    slope_upper: float = 0.608
    # Wysięg kreski za laskę w EM, nie w krotnościach laski: w 98 krojach długość
    # kreski nie zależy od grubości laski (korelacja -0,09), a model proporcjonalny
    # dawał w krojach grubych kreskę o 59% za długą (za szerokie ł/Ł).
    left: float = 0.094         # ile wystaje w lewo za laskę (em)
    left_upper: float = 0.093
    right: float = 0.100        # ile wystaje w prawo za laskę (em)
    right_upper: float = 0.176
    thick: float = 1.059        # grubość (× belka poprzeczna H)
    thick_upper: float = 1.185


# Wysięgi (left/right) - mediany z części kalibracyjnej korpusu (69 krojów) per wiaderko, mierzone
# w pasie kreski (bez stopki L i szeryfów);
# pozostałe parametry z wcześniejszej kalibracji.
STROKE = STROKE_SANS = StrokeModel(center=0.503, center_upper=0.470, slope=0.540, slope_upper=0.531,
                                   left=0.094, left_upper=0.093, right=0.100, right_upper=0.176,
                                   thick=0.907, thick_upper=0.977)
# kroje szeryfowe proste
STROKE_SERIF = StrokeModel(center=0.526, center_upper=0.489, slope=0.632, slope_upper=0.605,
                           left=0.093, left_upper=0.106, right=0.097, right_upper=0.188,
                           thick=1.121, thick_upper=1.148)
# kroje szeryfowe pochylone
STROKE_ITALIC = StrokeModel(center=0.527, center_upper=0.490, slope=0.526, slope_upper=0.533,
                            left=0.098, left_upper=0.125, right=0.123, right_upper=0.209,
                            thick=0.983, thick_upper=1.092)


def stroke_model(profile: FontProfile) -> StrokeModel:
    """Model przekreślenia wg wiaderka stylu (``style_bucket``)."""
    return {"sans": STROKE_SANS, "serif": STROKE_SERIF, "italic": STROKE_ITALIC}[style_bucket(profile)]


def stem_span(profile: FontProfile, base: str,
              model: StrokeModel | None = None) -> tuple[float, float, float]:
    """Laska ``l``/``L``: (lewa, prawa krawędź na wysokości kreski, wysokość)."""
    model = model or stroke_model(profile)
    path, box = profile.path(base), profile.box(base)
    upper = base.isupper() or profile.all_caps
    y = box.y0 + box.height * (model.center_upper if upper else model.center)
    spans = g.h_spans(path, y) or [(box.x0, box.x1)]
    # laska to skrajnie lewy odcinek (w "L" po prawej jest jeszcze stopka niżej)
    return spans[0][0], spans[0][1], y


def stroke(profile: FontProfile, base: str, model: StrokeModel | None = None) -> pathops.Path:
    """Ukośna kreska przez laskę, z pionowo ściętymi końcami."""
    model = model or stroke_model(profile)
    upper = base.isupper() or profile.all_caps
    left_edge, right_edge, cy = stem_span(profile, base, model)
    em = profile.upm
    x0 = left_edge - em * (model.left_upper if upper else model.left)
    x1 = right_edge + em * (model.right_upper if upper else model.right)
    slope = model.slope_upper if upper else model.slope
    half = profile.bar * (model.thick_upper if upper else model.thick) / 2
    cx = (left_edge + right_edge) / 2
    y_at = lambda x: cy + (x - cx) * slope
    return g.polygon([(x0, y_at(x0) - half), (x0, y_at(x0) + half),
                      (x1, y_at(x1) + half), (x1, y_at(x1) - half)])


# --- kreska i kropka (ostateczność: font nie ma nawet ` ani kropki nad i) ---

def acute_size(profile: FontProfile, upper: bool) -> tuple[float, float]:
    """(odstęp od litery, wysokość) rysowanej kreski."""
    em = profile.upm
    if upper:
        height = min(max(profile.cap_height * 0.22, em * 0.10), em * 0.17)
        gap = min(max(em * 0.05, em * 0.035), em * 0.07)
    else:
        height = min(max(profile.x_height * 0.33, em * 0.11), em * 0.19)
        gap = min(max(em * 0.06, em * 0.04), em * 0.085)
    return gap, height


def acute(profile: FontProfile, center: tuple[float, float], upper: bool) -> pathops.Path:
    """Klinowata kreska nachylona ~50°, grubsza u góry, jak w typowym akcencie.

    ``center`` to środek znaku - już z poprawką na kursywę (``Composer.anchor``);
    kształt jest rysowany prosto i pochylany razem z krojem wokół tego środka.
    """
    em = profile.upm
    stem = profile.cap_stem if upper else profile.stem
    _, height = acute_size(profile, upper)
    run = height * 0.75
    cx, cy = center
    x0, y0 = cx - run / 2, cy - height / 2
    x1, y1 = cx + run / 2, cy + height / 2
    pts = [(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * i / 4) for i in range(5)]
    wide = min(max(stem * 0.90, em * 0.035), height * 0.65)
    narrow = min(max(stem * 0.40, em * 0.018), wide * 0.60)
    shape = g.stroke_along(pts, [narrow + (wide - narrow) * i / 4 for i in range(5)])
    if profile.slant:
        shape = g.sheared(shape, profile.slant, cy)
    return shape


def dot(profile: FontProfile, center: tuple[float, float], upper: bool) -> pathops.Path:
    """Okrągła kropka o średnicy ~1,15 laski."""
    r = (profile.cap_stem if upper else profile.stem) * 0.58
    pts = [(center[0] + r * math.cos(a * math.pi / 16), center[1] + r * math.sin(a * math.pi / 16))
           for a in range(32)]
    return g.polygon(pts)
