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


# kroje bezszeryfowe proste: 26 krojów, IoU 0,623 (tools/calibrate.py --style sans)
OGONEK = OgonekModel(attach_a=0.638, attach_e=0.275, attach_A=0.402, attach_E=0.561,
                     bulge=0.167, bend=0.168, bottom_x=0.003, depth=0.208, tip_x=0.063,
                     tip_rise=0.731, root=0.849, tip=0.794, swell=0.061, size_by_xheight=-0.004)
# kroje szeryfowe proste: 25 krojów, IoU 0,545 (--style serif) - zaczep przy szeryfie
OGONEK_SERIF = OgonekModel(attach_a=0.741, attach_e=0.128, attach_A=0.819, attach_E=0.435,
                           bulge=0.192, bend=0.134, bottom_x=0.004, depth=0.190, tip_x=0.034,
                           tip_rise=0.523, root=0.844, tip=1.307, swell=0.079, size_by_xheight=-0.005)
# kroje pochyłe: 47 krojów, IoU 0,534 (--style italic) - kształt rysowany prosto,
# potem pochylany razem z literą (IoU 0,452 przy modelu bezszeryfowym)
OGONEK_ITALIC = OgonekModel(attach_a=0.646, attach_e=0.239, attach_A=0.431, attach_E=0.530,
                             bulge=0.174, bend=0.147, bottom_x=0.004, depth=0.208, tip_x=0.060,
                             tip_rise=0.670, root=0.895, tip=0.742, swell=0.064, size_by_xheight=-0.005)
_STEPS = 32


def is_italic(profile: FontProfile) -> bool:
    return abs(profile.slant) > ITALIC_SLANT


def ogonek_model(profile: FontProfile) -> OgonekModel:
    if is_italic(profile):
        return OGONEK_ITALIC
    return OGONEK_SERIF if profile.serif else OGONEK


def foot(profile: FontProfile, base: str) -> tuple[float, float, float]:
    """Prawa stopa litery: (lewy, prawy koniec, wysokość pomiaru)."""
    path, box = profile.path(base), profile.box(base)
    y = box.y0 + max(box.height * 0.04, profile.upm * 0.012)
    spans = g.h_spans(path, y) or [(box.x0, box.x1)]
    left, right = spans[-1]
    return left, right, y


def ogonek_root(profile: FontProfile, base: str,
                model: OgonekModel | None = None) -> tuple[float, float]:
    """Punkt nasady ogonka: (x, dolna krawędź litery w tym miejscu)."""
    model = model or ogonek_model(profile)
    left, right, _ = foot(profile, base)
    box = profile.box(base)
    stem = profile.cap_stem if base.isupper() else profile.stem
    x = right - model.attach_k(base) * stem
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


def ogonek(profile: FontProfile, base: str, model: OgonekModel | None = None) -> pathops.Path:
    """Ogonek pod literą ``base``, już na swoim miejscu (bez scalenia z literą)."""
    model = model or ogonek_model(profile)
    em = profile.upm
    scale = em * (profile.x_height / (em * 0.5)) ** model.size_by_xheight
    root = ogonek_root(profile, base, model)
    axis = ogonek_axis(model, scale, root)
    stem = profile.cap_stem if base.isupper() else profile.stem
    t0 = min(max(stem * model.root, em * 0.03), em * 0.11)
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
    left: float = 0.846         # ile wystaje w lewo za laskę (× laska)
    left_upper: float = 0.846
    right: float = 0.925        # ile wystaje w prawo za laskę (× laska)
    right_upper: float = 1.471
    thick: float = 1.059        # grubość (× belka poprzeczna H)
    thick_upper: float = 1.185


STROKE = STROKE_SANS = StrokeModel(center=0.490, center_upper=0.474, slope=0.612, slope_upper=0.597,
                                   left=0.779, left_upper=0.704, right=0.774, right_upper=1.343,
                                   thick=1.218, thick_upper=1.087)
# kroje szeryfowe proste: IoU 0,424 (tools/calibrate.py --model stroke --style serif)
STROKE_SERIF = StrokeModel(center=0.520, center_upper=0.491, slope=0.619, slope_upper=0.588,
                           left=0.841, left_upper=0.890, right=0.917, right_upper=1.519,
                           thick=1.349, thick_upper=1.236)
# kroje pochyłe: IoU 0,395 (--style italic)
STROKE_ITALIC = StrokeModel(center=0.521, center_upper=0.487, slope=0.515, slope_upper=0.531,
                            left=0.996, left_upper=0.819, right=1.075, right_upper=1.400,
                            thick=1.004, thick_upper=1.164)


def stroke_model(profile: FontProfile) -> StrokeModel:
    if is_italic(profile):
        return STROKE_ITALIC
    return STROKE_SERIF if profile.serif else STROKE_SANS


def stem_span(profile: FontProfile, base: str,
              model: StrokeModel | None = None) -> tuple[float, float, float]:
    """Laska ``l``/``L``: (lewa, prawa krawędź na wysokości kreski, wysokość)."""
    model = model or stroke_model(profile)
    path, box = profile.path(base), profile.box(base)
    upper = base.isupper()
    y = box.y0 + box.height * (model.center_upper if upper else model.center)
    spans = g.h_spans(path, y) or [(box.x0, box.x1)]
    # laska to skrajnie lewy odcinek (w "L" po prawej jest jeszcze stopka niżej)
    return spans[0][0], spans[0][1], y


def stroke(profile: FontProfile, base: str, model: StrokeModel | None = None) -> pathops.Path:
    """Ukośna kreska przez laskę, z pionowo ściętymi końcami."""
    model = model or stroke_model(profile)
    upper = base.isupper()
    left_edge, right_edge, cy = stem_span(profile, base, model)
    width = right_edge - left_edge
    stem = width / math.sqrt(1 + profile.slant ** 2)
    x0 = left_edge - stem * (model.left_upper if upper else model.left)
    x1 = right_edge + stem * (model.right_upper if upper else model.right)
    slope = model.slope_upper if upper else model.slope
    half = profile.bar * (model.thick_upper if upper else model.thick) / 2
    cx = (left_edge + right_edge) / 2
    y_at = lambda x: cy + (x - cx) * slope  # noqa: E731
    return g.polygon([(x0, y_at(x0) - half), (x0, y_at(x0) + half),
                      (x1, y_at(x1) + half), (x1, y_at(x1) - half)])


# --- kreska i kropka (ostateczność: font nie ma nawet ` ani kropki nad i) ---

def acute_size(profile: FontProfile, upper: bool) -> tuple[float, float]:
    """(odstęp od litery, wysokość) rysowanej kreski."""
    em = profile.upm
    return em * (0.05 if upper else 0.075), em * (0.13 if upper else 0.17)


def acute(profile: FontProfile, center: tuple[float, float], upper: bool) -> pathops.Path:
    """Klinowata kreska nachylona ~50°, grubsza u góry, jak w typowym akcencie.

    ``center`` to środek znaku - już z poprawką na kursywę (``Composer.anchor``);
    kształt jest rysowany prosto i pochylany razem z krojem wokół tego środka.
    """
    stem = profile.cap_stem if upper else profile.stem
    _, height = acute_size(profile, upper)
    run = height * 0.75
    cx, cy = center
    axis = [(cx - run / 2, cy - height / 2), (cx + run / 2, cy + height / 2)]
    wide, narrow = stem * 0.95, stem * 0.45
    shape = g.stroke_along(g.cubic_points(axis[0], axis[0], axis[1], axis[1], 4),
                           [narrow + (wide - narrow) * i / 4 for i in range(5)])
    if profile.slant:
        shape = g.sheared(shape, profile.slant, cy)
    return shape


def dot(profile: FontProfile, center: tuple[float, float], upper: bool) -> pathops.Path:
    """Okrągła kropka o średnicy ~1,15 laski."""
    r = (profile.cap_stem if upper else profile.stem) * 0.58
    pts = [(center[0] + r * math.cos(a * math.pi / 16), center[1] + r * math.sin(a * math.pi / 16))
           for a in range(32)]
    return g.polygon(pts)
