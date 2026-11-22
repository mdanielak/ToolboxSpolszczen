"""Pokrycie konturu na siatce - pomiar pól bez geometrii boolowskiej.

Miara jakości liczona na ``union``/``difference`` z skia-pathops bywała
zawodna: wąski szew po odjęciu litery bazowej potrafił dać pole rzędu
jednostek zamiast tysięcy, a ``difference`` - pole większe niż cała litera.
Tu pole liczymy inaczej: kontur jest dzielony na odcinki, a dla każdego
wiersza siatki wyznaczamy dokładne (w poziomie) odcinki tuszu według reguły
nonzero - tej samej, której używa TrueType i CFF. Wynik to ułamek pokrycia
każdego piksela (0..1).

Dzięki temu:

* suma kształtów to po prostu wspólna lista odcinków (nonzero = suma),
* "litera minus litera bazowa" to ``max(0, pokrycie_litery - pokrycie_bazy)`` -
  wspólne krawędzie znoszą się liczbowo, nie zostaje żaden szew,
* wynik jest ciągły wobec przesunięć w poziomie (dokładne końce odcinków),
  a w pionie próbkowany co wiersz - przy 1000 px/em to ułamek promila.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen

from . import geometry as g

# domyślna rozdzielczość pomiaru: pikseli na em
RES = 1000


@dataclass(frozen=True)
class Grid:
    """Siatka pomiaru: lewy dolny róg, krok (jednostki fontu na piksel), rozmiar."""
    x0: float
    y0: float
    step: float
    width: int
    height: int

    @classmethod
    def around(cls, boxes: Iterable[tuple[float, float, float, float] | None], step: float,
               margin: float = 0.0) -> Grid:
        found = [b for b in boxes if b is not None]
        if not found:
            return cls(0.0, 0.0, step, 1, 1)
        x0 = min(b[0] for b in found) - margin
        y0 = min(b[1] for b in found) - margin
        x1 = max(b[2] for b in found) + margin
        y1 = max(b[3] for b in found) + margin
        return cls(x0, y0, step, max(1, int(np.ceil((x1 - x0) / step)) + 1),
                   max(1, int(np.ceil((y1 - y0) / step)) + 1))

    def rows(self, y0: float, y1: float) -> Grid:
        """Ta sama siatka ograniczona do pasa ``y0..y1`` (w jednostkach fontu)."""
        r0 = max(0, int(np.floor((y0 - self.y0) / self.step)))
        r1 = min(self.height, int(np.ceil((y1 - self.y0) / self.step)))
        r1 = max(r1, r0 + 1)
        return Grid(self.x0, self.y0 + r0 * self.step, self.step, self.width, r1 - r0)


def _flat(polys: list[list[g.Point]]) -> np.ndarray:
    segs = []
    for poly in polys:
        pts = np.asarray(poly + [poly[0]], dtype=float)
        segs.append(np.hstack([pts[:-1], pts[1:]]))
    return np.vstack(segs) if segs else np.zeros((0, 4))


def path_edges(path, steps: int = 8) -> np.ndarray:
    """Odcinki konturu ``pathops.Path`` jako tablica (E, 4): x0, y0, x1, y1."""
    return _flat(g.polygons(path, steps))


def glyph_edges(glyph_set, name: str, steps: int = 8) -> np.ndarray:
    """Odcinki glifu prosto z fontu - bez skia-pathops (komponenty rozwinięte)."""
    rec = DecomposingRecordingPen(glyph_set)
    glyph_set[name].draw(rec)
    pen = g._FlattenPen(steps)
    rec.replay(pen)
    return _flat([p for p in pen.polys if len(p) > 2])


def edges_box(edges: np.ndarray) -> tuple[float, float, float, float] | None:
    if not len(edges):
        return None
    xs, ys = edges[:, [0, 2]], edges[:, [1, 3]]
    return float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())


def coverage(edges: np.ndarray, grid: Grid) -> np.ndarray:
    """Pokrycie (H, W) w [0, 1]; wiersz 0 to dół siatki.

    Dla każdego wiersza: przecięcia ze wszystkimi odcinkami, posortowane, z
    licznikiem obiegu (nonzero). Odcinki tuszu zamieniamy na pokrycie pikseli
    przez skumulowaną długość G(n) = suma po odcinkach clip(n, a, b) - a,
    liczoną histogramem - bez pętli po wierszach.
    """
    H, W = grid.height, grid.width
    if not len(edges):
        return np.zeros((H, W))
    ys = grid.y0 + (np.arange(H) + 0.5) * grid.step
    x0, y0, x1, y1 = (edges[:, i][None, :] for i in range(4))
    Y = ys[:, None]
    hit = (Y >= np.minimum(y0, y1)) & (Y < np.maximum(y0, y1))
    dy = np.where(y1 == y0, 1.0, y1 - y0)
    X = (x0 + (Y - y0) / dy * (x1 - x0) - grid.x0) / grid.step
    X = np.where(hit, X, np.inf)
    wind = np.where(hit, np.sign(y1 - y0), 0.0)
    order = np.argsort(X, axis=1, kind="stable")
    Xs = np.take_along_axis(X, order, axis=1)
    Ws = np.take_along_axis(wind, order, axis=1)
    cum = np.cumsum(Ws, axis=1)
    a, b = Xs[:, :-1], Xs[:, 1:]
    valid = (cum[:, :-1] != 0) & np.isfinite(b)
    rows = np.nonzero(valid)[0]
    A = np.clip(a[valid], 0, W)
    B = np.clip(b[valid], 0, W)
    cnt = np.zeros((2, H, W + 2))
    tot = np.zeros((2, H, W + 2))
    for k, v in enumerate((A, B)):
        idx = np.minimum(np.floor(v).astype(int) + 1, W + 1)
        np.add.at(cnt[k], (rows, idx), 1.0)
        np.add.at(tot[k], (rows, idx), v)
    cnt = np.cumsum(cnt, axis=2)[:, :, :W + 1]
    tot = np.cumsum(tot, axis=2)[:, :, :W + 1]
    n = np.arange(W + 1)[None, :]
    G = (n * cnt[0] - tot[0]) - (n * cnt[1] - tot[1])
    return np.clip(np.diff(G, axis=1), 0.0, 1.0)


def iou(a: np.ndarray, b: np.ndarray) -> float:
    """IoU dwóch pokryć (ułamkowych): suma minimów / suma maksimów."""
    total = float(np.maximum(a, b).sum())
    return float(np.minimum(a, b).sum()) / total if total > 0 else 1.0


def minus(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Pokrycie ``a`` bez ``b`` - wspólne krawędzie znoszą się."""
    return np.clip(a - b, 0.0, 1.0)


def mass_rows(cov: np.ndarray, eps: float = 0.5) -> tuple[int, int] | None:
    """Zakres wierszy, w których jest tusz (więcej niż ``eps`` piksela)."""
    rows = np.nonzero(cov.sum(axis=1) > eps)[0]
    return (int(rows[0]), int(rows[-1]) + 1) if len(rows) else None


def centroid(cov: np.ndarray) -> tuple[float, float] | None:
    """Środek masy (kolumna, wiersz) w pikselach."""
    total = cov.sum()
    if total <= 0:
        return None
    ys, xs = np.indices(cov.shape)
    return float((cov * xs).sum() / total), float((cov * ys).sum() / total)


def extent(cov: np.ndarray, axis: int, lo: float = 0.02, hi: float = 0.98) -> float:
    """Rozpiętość tuszu w pikselach między kwantylami masy (odporna na okruchy)."""
    profile = cov.sum(axis=axis)
    total = profile.sum()
    if total <= 0:
        return 0.0
    cdf = np.cumsum(profile) / total
    return float(np.searchsorted(cdf, hi) - np.searchsorted(cdf, lo) + 1)
