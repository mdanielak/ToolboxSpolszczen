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
    # hak (kursywa): ogonek wyrasta z zawinięcia i ogonkiem wychodzi w prawo.
    # Hak jest zaimplementowany, ale kalibracja go nie włącza - zmierzone
    # nie poprawia wyniku (audyt 5.5: kształt modelu wystarcza, brakuje
    # sygnału, który odróżnia kroje z hakiem od pozostałych).
    hook_len: float = 0.0   # długość haka w prawo od nasady (em); 0 = bez haka
    hook_rise: float = 0.50  # na jakiej głębokości (× depth) leży czubek haka
    hook_bow: float = 0.10   # wybrzuszenie haka (em)
    hook_thick: float = 0.60  # grubość haka u kolana (× laska)
    hook_tip: float = 0.30   # grubość czubka haka (× laska)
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

    @property
    def has_hook(self) -> bool:
        return self.hook_len > 0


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
_STEPS = 32


def is_italic(profile: FontProfile) -> bool:
    return abs(profile.slant) > ITALIC_SLANT


def ogonek_model(profile: FontProfile) -> OgonekModel:
    """Model ogonka: szeryfowość decyduje, pochylenie tylko przechyla.

    Pochylony bezszeryfowy (oblique) to wciąż bezszeryfowy. Osobny model
    dostaje pochylony szeryfowy - tam ogonek bywa hakiem wyrastającym
    z zawinięcia, a nie pochyloną prostą kreską.
    """
    if profile.serif:
        return OGONEK_ITALIC if is_italic(profile) else OGONEK_SERIF
    return OGONEK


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


def hook_axis(model: OgonekModel, scale: float, root: tuple[float, float]):
    """Oś haka: od kolana ogonka do czubka w prawo.

    Hak to osobny, grubszy kawałek ogonka - w krojach typograficznych (C059,
    Nimbus Roman, Z003) ogonek wychodzi z zawinięcia i ogonkiem wraca w prawo:
    gruby i tępy, a nie stępiony. Hak rysujemy OBOK osi ogonka, więc włączenie
    go nie przebudowuje całego kształtu.
    """
    rx, ry = root
    knee = (rx - model.bottom_x * scale, ry - model.depth * scale)
    tip = (rx + model.hook_len * scale, ry - model.depth * model.hook_rise * scale)
    c1 = (knee[0] + model.hook_bow * scale, knee[1])
    c2 = (tip[0] - model.hook_bow * scale, tip[1])
    return g.cubic_points(knee, c1, c2, tip, _STEPS)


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
    if model.has_hook:
        hook = hook_axis(model, scale, root)
        h0 = min(max(stem * model.hook_thick, em * 0.02), em * 0.13)
        h1 = min(max(stem * model.hook_tip, em * 0.01), em * 0.13)
        hwidths = [h0 + (h1 - h0) * (i / (len(hook) - 1)) for i in range(len(hook))]
        shape = g.union(shape, g.stroke_along(hook, hwidths))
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


STROKE = STROKE_SANS = StrokeModel(center=0.503, center_upper=0.470, slope=0.540, slope_upper=0.531,
                                   left=0.960, left_upper=0.812, right=0.999, right_upper=1.614,
                                   thick=0.907, thick_upper=0.977)
# kroje szeryfowe proste: IoU w paśmie 0,316 (tools/calibrate.py --model stroke --style serif)
STROKE_SERIF = StrokeModel(center=0.526, center_upper=0.489, slope=0.632, slope_upper=0.605,
                           left=0.929, left_upper=0.968, right=1.024, right_upper=1.591,
                           thick=1.121, thick_upper=1.148)
# kroje szeryfowe pochylone: IoU w paśmie 0,292 (--style italic)
STROKE_ITALIC = StrokeModel(center=0.527, center_upper=0.490, slope=0.526, slope_upper=0.533,
                            left=1.137, left_upper=1.146, right=1.296, right_upper=1.803,
                            thick=0.983, thick_upper=1.092)


def stroke_model(profile: FontProfile) -> StrokeModel:
    """Model przekreślenia: jak przy ogonku - szeryfowość, nie pochylenie."""
    if profile.serif:
        return STROKE_ITALIC if is_italic(profile) else STROKE_SERIF
    return STROKE_SANS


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
