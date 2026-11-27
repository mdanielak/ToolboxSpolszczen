"""Geometria konturów: cienka warstwa nad skia-pathops.

Cały pakiet operuje na ``pathops.Path`` w jednostkach fontu, oś Y w górę.
Po ``clean()`` ścieżka nie ma nakładek, a kontury zewnętrzne biegną przeciwnie
do ruchu wskazówek zegara (konwencja PostScript/CFF). TrueType chce odwrotnie
- odwrócenie robi dopiero zapis glifu (``fontpl.writer``).
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

import pathops
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import DecomposingRecordingPen

Point = tuple[float, float]
_FAR = 1e6


@dataclass(frozen=True)
class Box:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.y1 - self.y0

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2


def clean(path: pathops.Path) -> pathops.Path:
    """Usuwa nakładki i ujednolica kierunek konturów."""
    return pathops.simplify(path, fix_winding=True, keep_starting_points=False)


def glyph_path(glyph_set, name: str) -> pathops.Path:
    """Kontur glifu z rozwiniętymi komponentami, bez nakładek."""
    rec = DecomposingRecordingPen(glyph_set)
    glyph_set[name].draw(rec)
    path = pathops.Path()
    rec.replay(path.getPen())
    return clean(path)


def is_empty(path: pathops.Path) -> bool:
    return next(iter(path.contours), None) is None


def bounds(path: pathops.Path) -> Box | None:
    if is_empty(path):
        return None
    return Box(*path.bounds)


def area(path: pathops.Path) -> float:
    return 0.0 if is_empty(path) else abs(clean(path).area)


def union(*paths: pathops.Path) -> pathops.Path:
    if not paths:
        return pathops.Path()
    out = pathops.Path()
    out.addPath(paths[0])
    out = clean(out)
    for path in paths[1:]:
        out = pathops.op(out, clean(path), pathops.PathOp.UNION, fix_winding=True)
    return out


def difference(a: pathops.Path, b: pathops.Path) -> pathops.Path:
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE, fix_winding=True)


def intersection(a: pathops.Path, b: pathops.Path) -> pathops.Path:
    return pathops.op(a, b, pathops.PathOp.INTERSECTION, fix_winding=True)


def iou(a: pathops.Path, b: pathops.Path) -> float:
    """Pole części wspólnej / pole sumy - 1.0 to identyczne kształty."""
    return iou_prepared(drop_thin(a), drop_thin(b))


def iou_prepared(a: pathops.Path, b: pathops.Path) -> float:
    """IoU dla operandów już oczyszczonych (``drop_thin``).

    W kalibracji operand z projektanta jest stały przez tysiące wywołań —
    oczyszczenie raz, potem tylko ta funkcja.
    """
    # bez ``union``: skia-pathops potrafił w nim zgubić pole (wynik > 1).
    # |A u B| = |A| + |B| - |A n B|, a część wspólna nie może być większa
    # od mniejszego operandu - inaczej operacja kłamie i wynik obcinamy.
    inter, aa, ab = area(intersection(a, b)), area(a), area(b)
    inter = min(inter, aa, ab)
    total = aa + ab - inter
    return inter / total if total > 0 else 1.0


def transformed(path: pathops.Path, xx=1.0, xy=0.0, yx=0.0, yy=1.0,
                dx=0.0, dy=0.0) -> pathops.Path:
    """Kopia ścieżki po przekształceniu afinicznym (macierz jak w fontTools)."""
    out = pathops.Path()
    out.addPath(path)
    return out.transform(xx, xy, yx, yy, dx, dy)


def translated(path: pathops.Path, dx: float, dy: float) -> pathops.Path:
    return transformed(path, dx=dx, dy=dy)


def sheared(path: pathops.Path, slant: float, origin_y: float = 0.0) -> pathops.Path:
    """Pochylenie kursywy: x += slant * (y - origin_y)."""
    return transformed(path, 1, 0, slant, 1, -slant * origin_y, 0)


def mirrored_x(path: pathops.Path) -> pathops.Path:
    """Lustro w poziomie względem środka ramki."""
    box = bounds(path)
    if box is None:
        return pathops.Path()
    return clean(transformed(path, -1, 0, 0, 1, box.x0 + box.x1, 0))


def rect(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    return polygon([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])


def polygon(points: Sequence[Point]) -> pathops.Path:
    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo(points[0])
    for point in points[1:]:
        pen.lineTo(point)
    pen.closePath()
    return clean(path)


def contours(path: pathops.Path) -> list[pathops.Path]:
    """Każdy kontur jako osobna ścieżka (dziury zostają przy swoich obrysach)."""
    parts: list[pathops.Path] = []
    for contour in path.contours:
        part = pathops.Path()
        part.addPath(contour)
        parts.append(part)
    # dziura sama w sobie ma "ujemne" pole - doklejamy ją do obrysu, który ją zawiera
    outers = [p for p in parts if not p.clockwise]
    holes = [p for p in parts if p.clockwise]
    for hole in holes:
        hb = hole.bounds
        probe = ((hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2)
        for outer in outers:
            if outer.contains(probe) or _box_inside(hb, outer.bounds):
                outer.addPath(hole)
                break
    return outers


def _box_inside(inner, outer) -> bool:
    return (inner[0] >= outer[0] and inner[1] >= outer[1]
            and inner[2] <= outer[2] and inner[3] <= outer[3])


def drop_slivers(path: pathops.Path, min_area: float) -> pathops.Path:
    """Bez okruchów: konturów (także dziur) o polu mniejszym niż ``min_area``.

    Suma litery i znaku potrafi zostawić dziurkę 1×1 jednostki tam, gdzie oba
    kontury prawie się stykają. Taki zdegenerowany kontur psuje późniejsze
    operacje logiczne (``fix_winding`` źle ustala kierunek) i bywa widoczny
    w rasteryzacji jako kropka.
    """
    out = pathops.Path()
    dropped = False
    for contour in path.contours:
        part = pathops.Path()
        part.addPath(contour)
        if abs(part.area) < min_area:
            dropped = True
            continue
        out.addPath(part)
    return clean(out) if dropped else path


def drop_thin(path: pathops.Path, max_ratio: float = 0.01,
              max_fill: float = 0.1) -> pathops.Path:
    """Bez wąskich smug: konturów znikomych wobec głównego kształtu.

    Odjęcie znaku od litery bazowej zostawia pasek wzdłuż wspólnej krawędzi.
    Smuga jest znikoma (ułamek procenta pola głównego konturu), ale psuje
    ``union``: skia-pathops liczy z nią wynik rzędu jednostek, przez co
    ``iou`` wychodzi rzędu setek zamiast ułamka. Smugę odróżniamy po
    wypełnieniu prostokąta obrysu - smuga wypełnia ułamek procenta,
    a prawdziwy znak połowę.

    ``max_ratio`` - próg pola względem największego konturu,
    ``max_fill`` - próg wypełnienia prostokąta obrysu.
    """
    contours = list(path.contours)
    if len(contours) <= 1:  # jeden kontur nie ma czego z nim porównywać
        return path
    parts = []
    for contour in contours:
        part = pathops.Path()
        part.addPath(contour)
        parts.append(part)
    biggest = max(abs(p.area) for p in parts)
    if biggest <= 0:
        return path
    out = pathops.Path()
    dropped = False
    for part in parts:
        size = abs(part.area)
        box = bounds(part)
        fill = (size / (box.width * box.height)
                if box is not None and box.width > 0 and box.height > 0 else 1.0)
        if size < biggest * max_ratio and fill < max_fill:
            dropped = True
            continue
        out.addPath(part)
    return out if dropped else path


def pieces(path: pathops.Path, keep) -> pathops.Path:
    """Suma tych kawałków (obrys + jego dziury), dla których ``keep(Box)``."""
    out = pathops.Path()
    for part in contours(path):
        box = bounds(part)
        if box is not None and keep(box):
            out.addPath(part)
    return clean(out)


def h_spans(path: pathops.Path, y: float) -> list[tuple[float, float]]:
    """Poziome odcinki tuszu na wysokości ``y``, od lewej."""
    cut = intersection(path, rect(-_FAR, y - 0.5, _FAR, y + 0.5))
    return _merge(sorted((c.bounds[0], c.bounds[2]) for c in cut.contours))


def v_spans(path: pathops.Path, x: float) -> list[tuple[float, float]]:
    """Pionowe odcinki tuszu na prostej ``x``, od dołu."""
    cut = intersection(path, rect(x - 0.5, -_FAR, x + 0.5, _FAR))
    return _merge(sorted((c.bounds[1], c.bounds[3]) for c in cut.contours))


def _merge(spans: Iterable[tuple[float, float]]) -> list[tuple[float, float]]:
    merged: list[list[float]] = []
    for a, b in spans:
        if merged and a <= merged[-1][1] + 0.5:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


def band_box(path: pathops.Path, y0: float, y1: float) -> Box | None:
    """Ramka tuszu ograniczonego do pasa ``y0..y1``."""
    return bounds(intersection(path, rect(-_FAR, y0, _FAR, y1)))


# --- budowa kształtów z osi i profilu grubości ------------------------------

def cubic_points(p0: Point, p1: Point, p2: Point, p3: Point, steps: int) -> list[Point]:
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def stroke_along(axis: Sequence[Point], widths: Sequence[float]) -> pathops.Path:
    """Obrys pędzla: oś ``axis`` z grubością ``widths[i]`` w każdym punkcie.

    Krawędzie są wygładzane krzywymi (punkty kontrolne w połowie odcinków),
    więc kształt nie ma wielokątnych "schodków" nawet przy dużym powiększeniu.
    """
    left: list[Point] = []
    right: list[Point] = []
    last = len(axis) - 1
    for i, (x, y) in enumerate(axis):
        ax, ay = axis[max(i - 1, 0)]
        bx, by = axis[min(i + 1, last)]
        dx, dy = bx - ax, by - ay
        norm = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / norm * widths[i] / 2, dx / norm * widths[i] / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    ring = left + right[::-1]
    path = pathops.Path()
    pen = path.getPen()
    # krzywa kwadratowa przez środki odcinków = gładki obrys bez załamań
    mids = [((ring[i][0] + ring[(i + 1) % len(ring)][0]) / 2,
             (ring[i][1] + ring[(i + 1) % len(ring)][1]) / 2) for i in range(len(ring))]
    pen.moveTo(mids[-1])
    for i, point in enumerate(ring):
        if i in (0, len(left) - 1, len(left), len(ring) - 1):
            # rogi na końcach pędzla zostają ostre (ścięcie nasady i czubka)
            pen.lineTo(point)
            pen.lineTo(mids[i])
        else:
            pen.qCurveTo(point, mids[i])
    pen.closePath()
    return clean(path)


class _FlattenPen(BasePen):
    """Zamienia krzywe na łamane (do rasteryzacji i pomiarów)."""

    def __init__(self, steps: int):
        super().__init__(None)
        self.steps = steps
        self.polys: list[list[Point]] = []

    def _moveTo(self, pt):
        self.polys.append([pt])

    def _lineTo(self, pt):
        self.polys[-1].append(pt)

    def _curveToOne(self, c1, c2, pt):
        p0 = self._getCurrentPoint()
        self.polys[-1].extend(cubic_points(p0, c1, c2, pt, self.steps)[1:])

    def _qCurveToOne(self, c, pt):
        p0 = self._getCurrentPoint()
        c1 = (p0[0] + 2 / 3 * (c[0] - p0[0]), p0[1] + 2 / 3 * (c[1] - p0[1]))
        c2 = (pt[0] + 2 / 3 * (c[0] - pt[0]), pt[1] + 2 / 3 * (c[1] - pt[1]))
        self.polys[-1].extend(cubic_points(p0, c1, c2, pt, self.steps)[1:])


def polygons(path: pathops.Path, steps: int = 8) -> list[list[Point]]:
    """Kontury jako wielokąty (krzywe podzielone na ``steps`` odcinków)."""
    pen = _FlattenPen(steps)
    path.draw(pen)
    return [p for p in pen.polys if len(p) > 2]
