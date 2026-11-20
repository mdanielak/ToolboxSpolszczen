"""Składanie polskiej litery: wybór źródła znaku, ustawienie, scalenie.

Zasady ustawienia pochodzą z pomiarów 98 krojów z prawdziwymi polskimi
literami (``tools/calibrate.py``, ``tools/measure_anchors.py``):

* litera z ogonkiem/kreską/kropką ma DOKŁADNIE szerokość litery bazowej -
  ogonek może wystawać poza nią (tak robią wszystkie zmierzone kroje),
  wyjątek: ``ł``, którego kreska wyszłaby poza szerokość ``l`` - wtedy litera
  jest poszerzana symetrycznie (tak robi 38 z 98 krojów; nie w krojach mono),
* kreska nad minuskułą stoi na tej samej wysokości co w ``é``/``ó`` - nie
  "nad każdą literą osobno",
* kropka ``ż`` to kropka znad ``i``: ten sam rozmiar i ta sama wysokość,
* kropka ``Ż`` ma środek na wysokości środka kreski w ``Ó``,
* kreska ``ł`` ma grubość belki poprzecznej ``H``.
"""

from __future__ import annotations

from dataclasses import dataclass

import pathops

from . import donors, synth
from . import geometry as g
from .polish import Mark, PolishLetter
from .profile import FontProfile


# Środek kreski względem ``Composer.top_center`` litery, jako ułamek jej
# szerokości - mediany z 98 krojów (``tools/measure_anchors.py``). Kreska stoi
# zawsze na prawo od środka (jest ukośna), ale nad ``c`` wyraźnie bardziej
# niż nad ``o``, a nad ``N`` prawie na środku.
ACUTE_SHIFT = {
    "o": 0.129, "e": 0.141, "a": 0.114, "u": 0.120, "y": 0.091,
    "c": 0.183, "n": 0.140, "s": 0.156, "z": 0.113,
    "O": 0.107, "E": 0.092, "A": 0.098, "U": 0.083, "Y": 0.069,
    "C": 0.161, "N": 0.064, "S": 0.121, "Z": 0.080,
}
DOT_SHIFT = {"z": 0.009, "e": 0.032, "c": 0.084, "g": 0.004,
             "Z": 0.007, "E": 0.030, "C": 0.090, "G": 0.082, "I": 0.004}
# Przesunięcie zmierzone na dawcy (np. nad ``ó``) przenosimy na nową literę
# z tą wagą: krój, który stawia kreski bardziej centralnie niż mediana, robi
# to nad wszystkimi literami. 0 = same mediany, 1 = pełne przeniesienie.
DONOR_SHIFT_WEIGHT = 0.5


@dataclass(frozen=True)
class Built:
    letter: PolishLetter
    path: pathops.Path
    advance: int
    base_glyph: str
    method: str  # "font" (znak z tego fontu), "bliźniak", "rysowany"
    source: str  # skąd dokładnie, np. "kreska z é"


class Composer:
    def __init__(self, profile: FontProfile, skip: set[str] = frozenset(),
                 twin: FontProfile | None = None):
        self.p = profile
        self.skip = set(skip)
        self.twin = twin

    # --- punkty odniesienia ---------------------------------------------------

    def top_center(self, char: str) -> float:
        """Środek optyczny góry litery: środek tuszu w górnych 40% wysokości."""
        box = self.p.box(char)
        band = g.band_box(self.p.path(char), box.y0 + box.height * 0.6, box.y1 + 1)
        return (band or box).cx

    def shift_of(self, char: str, table: dict[str, float]) -> float:
        return table.get(char, sum(table.values()) / len(table))

    def anchor(self, char: str, table: dict[str, float], height: float, extra: float = 0.0) -> float:
        """Środek znaku nad literą na wysokości ``height`` (z poprawką kursywy).

        ``extra`` - dodatkowe przesunięcie (ułamek szerokości litery), np. styl
        kroju zmierzony na dawcy.
        """
        box = self.p.box(char)
        shift = self.shift_of(char, table) + extra
        return self.top_center(char) + shift * box.width + self.p.slant * (height - box.y1)

    def measured_shift(self, donor: donors.Donor, table: dict[str, float]) -> float:
        """O ile projektant postawił znak dawcy inaczej niż mediana (ułamek szerokości)."""
        base = donor.base
        if not base or base not in table or not self.p.has(base):
            return 0.0
        src, box = self.p.box(base), donor.box
        cx = box.cx - self.p.slant * (box.cy - src.y1)  # w osi pochylenia
        measured = (cx - self.top_center(base)) / src.width
        return measured - table[base]

    # --- budowa ---------------------------------------------------------------

    def build(self, letter: PolishLetter) -> Built | None:
        base_glyph = self.p.glyph_name(letter.base)
        if base_glyph is None or self.p.box(letter.base) is None:
            return None
        advance = self.p.advance(base_glyph)
        twin = self._from_twin(letter)
        if twin is not None:
            return Built(letter, twin, advance, base_glyph, "bliźniak", "ten sam krój z innego pliku")
        make = {Mark.ACUTE: self._acute, Mark.DOT: self._dot,
                Mark.OGONEK: self._ogonek, Mark.STROKE: self._stroke}[letter.mark]
        mark, method, source = make(letter)
        if self.p.pixel_unit:
            path = self._add_pixels(self.p.path(letter.base), mark)
        else:
            path = g.drop_slivers(g.union(self.p.path(letter.base), mark), (self.p.upm * 0.004) ** 2)
            if letter.mark is Mark.STROKE:
                path, advance = self._widen(letter, path, advance)
        return Built(letter, path, advance, base_glyph, method, source)

    # --- kreska -----------------------------------------------------------------

    def _acute_placed(self, base: str, upper: bool) -> tuple[pathops.Path, str, str]:
        target = self.p.box(base)
        for donor in donors.acutes(self.p, upper, self.skip):
            box = donor.box
            if donor.base:  # wycięty z gotowej litery: przenosimy jego wysokość
                src = self.p.box(donor.base)
                same_case = donor.base.isupper() == upper
                # ta sama wielkość liter: projektant trzyma wszystkie kreski na
                # jednej wysokości; między wielkościami przenosimy odstęp
                dy = 0.0 if same_case else (target.y1 - src.y1) - 0.25 * (box.y0 - src.y1)
                extra = DONOR_SHIFT_WEIGHT * self.measured_shift(donor, ACUTE_SHIFT) if same_case else 0.0
            else:  # znak samodzielny: wysokość jak nad minuskułą
                gap = max(box.y0 - self.p.x_height, self.p.upm * 0.04)
                if upper:
                    gap *= 0.75
                dy = target.y1 + gap - box.y0 if upper or box.y0 < self.p.x_height else 0.0
                extra = 0.0
            dx = self.anchor(base, ACUTE_SHIFT, box.cy + dy, extra) - box.cx
            return g.translated(donor.path, dx, dy), "font", f"kreska {donor.source}"
        gap, height = synth.acute_size(self.p, upper)
        cy = target.y1 + gap + height / 2
        center = (self.anchor(base, ACUTE_SHIFT, cy), cy)
        return synth.acute(self.p, center, upper), "rysowany", "kreska rysowana"

    def _acute(self, letter: PolishLetter):
        return self._acute_placed(letter.base, letter.upper)

    # --- kropka -----------------------------------------------------------------

    def _dot(self, letter: PolishLetter):
        base, upper = letter.base, letter.upper
        target = self.p.box(base)
        center_y = None
        if upper:  # kropka Ż: środek na wysokości środka kreski Ó (98 krojów)
            acute, _, _ = self._acute_placed(base, True)
            center_y = g.bounds(acute).cy
        for donor in donors.dots(self.p, upper, self.skip):
            box = donor.box
            if donor.base in ("i", "j"):
                cy = center_y if upper else box.cy  # kropka ż = kropka i, ta sama wysokość
            elif donor.base and donor.base.isupper() == upper:
                cy = box.cy  # z ė/ċ: ta sama wysokość, co u projektanta
            else:
                cy = center_y if upper else target.y1 + (box.cy - box.y0) + self.p.upm * 0.06
            cx = self.anchor(base, DOT_SHIFT, cy)
            return g.translated(donor.path, cx - box.cx, cy - box.cy), "font", f"kropka {donor.source}"
        cy = center_y if upper else target.y1 + self.p.upm * 0.12
        return (synth.dot(self.p, (self.anchor(base, DOT_SHIFT, cy), cy), upper),
                "rysowany", "kropka rysowana")

    # --- ogonek -----------------------------------------------------------------

    def _ogonek(self, letter: PolishLetter):
        base = letter.base
        model = synth.ogonek_model(self.p)
        root_x, root_y = synth.ogonek_root(self.p, base, model)
        for donor in donors.ogoneks(self.p, self.skip, letter.upper):
            box = donor.box
            # nasada dawcy: środek jego najwyższego pasa (tam stykał się z literą)
            top = g.band_box(donor.path, box.y1 - self.p.upm * 0.03, box.y1 + 1) or box
            dx = root_x - top.cx
            dy = root_y - box.y1
            mark = g.translated(donor.path, dx, dy)
            # mostek w górę, żeby ogonek zrósł się z literą o innym spodzie
            bridge = g.rect(top.x0 + dx, root_y - self.p.upm * 0.01,
                            top.x1 + dx, root_y + self.p.upm * model.merge)
            mark = g.union(mark, g.intersection(bridge, g.translated(
                g.rect(box.x0, box.y1 - self.p.upm * 0.03, box.x1, box.y1 + self.p.upm), dx, dy)))
            return mark, "font", f"ogonek {donor.source}"
        return synth.ogonek(self.p, base, model), "rysowany", "ogonek rysowany"

    # --- przekreślenie ----------------------------------------------------------

    def _stroke(self, letter: PolishLetter):
        base = letter.base
        model = synth.stroke_model(self.p)
        for donor in donors.strokes(self.p, self.skip):
            src_l, src_r, _ = synth.stem_span(self.p, donor.base, model)
            dst_l, dst_r, _ = synth.stem_span(self.p, base, model)
            dx = (dst_l + dst_r) / 2 - (src_l + src_r) / 2
            src_box, dst_box = self.p.box(donor.base), self.p.box(base)
            # wysokość przenosimy proporcjonalnie do wysokości litery
            cy = dst_box.y0 + (donor.box.cy - src_box.y0) / src_box.height * dst_box.height
            return g.translated(donor.path, dx, cy - donor.box.cy), "font", f"kreska {donor.source}"
        return synth.stroke(self.p, base, model), "rysowany", "kreska rysowana"

    def _widen(self, letter: PolishLetter, path: pathops.Path, advance: int) -> tuple[pathops.Path, int]:
        """``ł``: kreska nie może wejść w sąsiednie litery - poszerz symetrycznie.

        Wielka ``Ł`` zostaje (projektanci zostawiają ujemny lewy margines), kroje
        mono też - zmiana szerokości rozbiłaby siatkę znaków.
        """
        if letter.upper or self.p.monospace:
            return path, advance
        base = self.p.box(letter.base)
        box = g.bounds(path)
        # kreska może wystawać najwyżej tyle, ile wystaje samo l (w kursywie l
        # ma często ujemny margines - to zamysł projektanta, nie błąd)
        need_l = max(0.0, min(base.x0, 0.0) - box.x0)
        need_r = max(0.0, box.x1 - advance + min(advance - base.x1, 0.0))
        if need_l < 1 and need_r < 1:
            return path, advance
        shift = round(need_l)
        return g.translated(path, shift, 0), int(advance + shift + round(need_r))

    # --- bliźniak i fonty pikselowe ---------------------------------------------

    def _from_twin(self, letter: PolishLetter) -> pathops.Path | None:
        """Gotowa litera z tego samego kroju - tylko gdy litera bazowa się zgadza."""
        twin = self.twin
        if twin is None or not twin.has(letter.char) or not twin.has(letter.base):
            return None
        scale = self.p.upm / twin.upm
        ours = self.p.path(letter.base)
        theirs = g.transformed(twin.path(letter.base), scale, 0, 0, scale)
        dx = g.bounds(ours).x0 - g.bounds(theirs).x0
        dy = g.bounds(ours).y0 - g.bounds(theirs).y0
        if g.iou(ours, g.translated(theirs, dx, dy)) < 0.985:
            return None  # inna wersja kroju - nie mieszamy rysunków
        full = g.transformed(twin.path(letter.char), scale, 0, 0, scale, dx, dy)
        return g.union(ours, g.difference(full, g.translated(theirs, dx, dy)))

    def _add_pixels(self, base: pathops.Path, mark: pathops.Path) -> pathops.Path:
        """Font pikselowy: znak jako piksele siatki dołożone do NIETKNIĘTEJ litery.

        Bez sumy logicznej konturów: piksele stykające się tylko rogami tworzą
        osobne kontury, a suma potrafi wtedy zamalować oczko litery (``a`` -> kleks).
        Dokładamy wyłącznie piksele, których litera nie ma, łącząc je w poziome
        odcinki - bez nakładek, więc wynik jest ten sam przy każdej regule wypełniania.
        """
        unit = self.p.pixel_unit
        box = g.bounds(mark)
        sub = 4
        rows: dict[int, list[int]] = {}
        for gy in range(int(box.y0 // unit) - 1, int(box.y1 // unit) + 2):
            for gx in range(int(box.x0 // unit) - 1, int(box.x1 // unit) + 2):
                center = ((gx + 0.5) * unit, (gy + 0.5) * unit)
                if base.contains(center):
                    continue
                hits = sum(mark.contains(((gx + (i + 0.5) / sub) * unit, (gy + (j + 0.5) / sub) * unit))
                           for i in range(sub) for j in range(sub))
                if hits >= sub * sub * 0.4:
                    rows.setdefault(gy, []).append(gx)
        out = pathops.Path()
        out.addPath(base)
        for gy, xs in rows.items():
            run_start = prev = xs[0]
            for gx in xs[1:] + [None]:
                if gx is not None and gx == prev + 1:
                    prev = gx
                    continue
                out.addPath(g.rect(run_start * unit, gy * unit, (prev + 1) * unit, (gy + 1) * unit))
                if gx is not None:
                    run_start = prev = gx
        return out
