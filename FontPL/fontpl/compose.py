"""Składanie polskiej litery: wybór źródła znaku, ustawienie, scalenie.

Zasady ustawienia pochodzą z pomiarów 98 krojów z prawdziwymi polskimi
literami (``tools/calibrate.py``, ``tools/measure_anchors.py``):

* litera z ogonkiem/kreską/kropką ma DOKŁADNIE szerokość litery bazowej -
  ogonek może wystawać poza nią (tak robią wszystkie zmierzone kroje),
  kreska ``ł`` też wystaje w lewo (71 krojów na 98, mediana 31 jednostek), ale komórka
  zostaje szerokości ``l``: projektanci poszerzają ją tylko w 39 krojach na 98,
* kreska nad minuskułą stoi na tej samej wysokości co w ``é``/``ó`` - nie
  "nad każdą literą osobno",
* kropka ``ż`` to kropka znad ``i``: ten sam rozmiar i ta sama wysokość,
* kropka ``Ż`` ma środek na wysokości środka kreski w ``Ó``,
* kreska ``ł`` ma grubość belki poprzecznej ``H``.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass, replace
from functools import cached_property

import pathops

from . import accent_transfer as transfer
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
# Kreskę przenoszoną z dawcy z literą bazową (``é`` -> ``ć``) ustawiamy wg
# tabel z ``accent_transfer`` (``tools/fit_accent_transfer.py``): dla każdej
# pary (dawca, cel) mediana położenia + część odchylenia dawcy od jego mediany,
# mierzona względem ``top_center`` albo środka ramki - tego, który na części
# kalibracyjnej korpusu przewidywał położenie lepiej. Odchylenie kroju od
# mediany przenosi się między literami (np. É->Ó: korelacja +0,87 względem
# środka ramki), ale nie dla każdej pary tak samo.
# Dla par spoza tabeli: ``top_center`` i ta waga.
DONOR_SHIFT_WEIGHT = 0.5


@dataclass(frozen=True)
class Built:
    letter: PolishLetter
    path: pathops.Path
    advance: int
    base_glyph: str
    method: str  # "font" (znak z tego fontu), "bliźniak", "rysowany"
    source: str  # skąd dokładnie, np. "kreska z é"
    detached_mark: pathops.Path | None = None


class Composer:
    def __init__(self, profile: FontProfile, skip: set[str] = frozenset(),
                 twin: FontProfile | None = None, drawn_accents: bool = False,
                 mirror_grave: bool = True, widen_l: bool = False,
                 drawn_ogoneks: bool = False, adaptive_marks: bool = False):
        self.p = profile
        self.skip = set(skip)
        self.twin = twin
        self.drawn_accents = drawn_accents
        self.mirror_grave = mirror_grave
        self.widen_l = widen_l
        self.drawn_ogoneks = drawn_ogoneks
        self.adaptive_marks = adaptive_marks
        self._acute_donors = {}
        self._centers = {}

    # --- punkty odniesienia ---------------------------------------------------

    def top_center(self, char: str) -> float:
        """Środek optyczny góry litery: środek tuszu w górnych 40% wysokości."""
        if char not in self._centers:
            box = self.p.box(char)
            band = g.band_box(self.p.path(char), box.y0 + box.height * 0.6, box.y1 + 1)
            self._centers[char] = (band or box).cx
        return self._centers[char]

    def shift_of(self, char: str, table: dict[str, float]) -> float:
        key = char.upper() if self.p.all_caps else char
        return table.get(key, sum(table.values()) / len(table))

    def anchor(self, char: str, table: dict[str, float], height: float, extra: float = 0.0) -> float:
        """Środek znaku nad literą na wysokości ``height`` (z poprawką kursywy).

        ``extra`` - dodatkowe przesunięcie (ułamek szerokości litery), np. styl
        kroju zmierzony na dawcy.
        """
        box = self.p.box(char)
        shift = self.shift_of(char, table) + extra
        return self.top_center(char) + shift * box.width + self.p.slant * (height - box.y1)

    def _accent_ref(self, base: str, ref: str) -> float:
        return self.top_center(base) if ref == "top" else self.p.box(base).cx

    def transferred_x(self, donor: donors.Donor, base: str, height: float) -> float | None:
        """Środek kreski nad ``base`` przeniesiony z dawcy (``None``: brak danych)."""
        src_base = donor.base
        if not src_base or not self.p.has(src_base):
            return None
        src_key = src_base.upper() if self.p.all_caps else src_base
        dst_key = base.upper() if self.p.all_caps else base
        ref, weight = transfer.ACUTE_TRANSFER.get((src_key, dst_key), ("top", DONOR_SHIFT_WEIGHT))
        medians = transfer.ACUTE_TOP if ref == "top" else transfer.ACUTE_BOX
        if src_key not in medians or dst_key not in medians:
            return None
        src, box = self.p.box(src_base), donor.box
        cx = box.cx - self.p.slant * (box.cy - src.y1)  # w osi pochylenia
        deviation = (cx - self._accent_ref(src_base, ref)) / src.width - medians[src_key]
        target = self.p.box(base)
        return (self._accent_ref(base, ref) + (medians[dst_key] + weight * deviation) * target.width
                + self.p.slant * (height - target.y1))

    # --- budowa ---------------------------------------------------------------

    def mark(self, letter: PolishLetter) -> tuple[pathops.Path, str, str] | None:
        """Sam znak (bez litery bazowej), już na swoim miejscu: (kontur, metoda, źródło).

        Do składania liter poza konturami fontu - np. w atlasie TMP, gdzie
        literę bazową bierzemy piksel w piksel z atlasu, a dorysowujemy tylko znak.
        """
        if self.p.glyph_name(letter.base) is None or self.p.box(letter.base) is None:
            return None
        make = {Mark.ACUTE: self._acute, Mark.DOT: self._dot,
                Mark.OGONEK: self._ogonek, Mark.STROKE: self._stroke}[letter.mark]
        return make(letter)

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
        detached_mark = None
        if self.p.pixel_unit:
            path = self._add_pixels(self.p.path(letter.base), mark)
        elif letter.mark in (Mark.ACUTE, Mark.DOT):
            base_path = self.p.path(letter.base)
            mark_clean = g.drop_slivers(mark, (self.p.upm * 0.004) ** 2)
            if g.is_empty(g.intersection(base_path, mark_clean)):
                path = pathops.Path()
                path.addPath(base_path)
                path.addPath(mark_clean)
                detached_mark = mark_clean
            else:
                path = g.drop_slivers(g.union(base_path, mark), (self.p.upm * 0.004) ** 2)
        else:
            path = g.drop_slivers(g.clean(g.union(self.p.path(letter.base), mark)), (self.p.upm * 0.004) ** 2)
        if self.widen_l and letter.char in ("ł", "Ł"):
            base_box = g.bounds(self.p.path(letter.base))
            res_box = g.bounds(path)
            if base_box is not None and res_box is not None:
                pad_left = max(0.0, base_box.x0 - res_box.x0)
                pad_right = max(0.0, res_box.x1 - base_box.x1)
                if pad_left > 0 or pad_right > 0:
                    path = g.translated(path, round(pad_left), 0)
                    advance = int(advance + round(pad_left + pad_right))
        return Built(letter, path, advance, base_glyph, method, source, detached_mark=detached_mark)

    # --- kreska -----------------------------------------------------------------

    def _acute_placed(self, base: str, upper: bool) -> tuple[pathops.Path, str, str]:
        target = self.p.box(base)
        em = self.p.upm
        eff_upper = upper or self.p.all_caps
        min_gap = max(em * 0.02, float(self.p.pixel_unit or 0))
        cap_ref = target.y1
        if eff_upper and target.y1 <= self.p.cap_height + 0.04 * em:
            cap_ref = self.p.cap_height
        cap_min_gap = max(em * 0.025, float(self.p.pixel_unit or 0))
        if not self.drawn_accents:
            if eff_upper not in self._acute_donors:
                candidates = donors.acutes(self.p, eff_upper, self.skip, allow_mirror_grave=self.mirror_grave)
                self._acute_donors[eff_upper] = next(iter(candidates), None)
            donor = self._acute_donors[eff_upper]
            if donor is not None:
                box = donor.box
                if donor.base:  # wycięty z gotowej litery: przenosimy jego wysokość
                    src = self.p.box(donor.base)
                    same_case = (donor.base.isupper() or self.p.all_caps) == eff_upper
                    if same_case:
                        # ta sama wielkość liter: projektant trzyma kreski na jednej wysokości;
                        # chronimy tylko przed stykaniem/zlewaniem z wyższą literą (np. ozdobne s)
                        dy = 0.0
                        if box.y0 < target.y1 + em * 0.015:
                            dy = target.y1 + min_gap - box.y0
                        placed_x = self.transferred_x(donor, base, box.cy + dy)
                    else:
                        src_gap = max(box.y0 - src.y1, em * 0.03)
                        dst_gap = src_gap * 0.75 if eff_upper else src_gap * 1.25
                        dst_gap = min(max(dst_gap, em * (0.03 if eff_upper else 0.04)),
                                      em * (0.085 if eff_upper else 0.115))
                        if eff_upper:
                            dy = max(cap_ref + dst_gap, target.y1 + cap_min_gap) - box.y0
                        else:
                            dy = target.y1 + dst_gap - box.y0
                        placed_x = None
                else:  # znak samodzielny: pilnujemy sensownego odstępu od góry litery
                    raw_gap = box.y0 - self.p.x_height
                    if not eff_upper:
                        if 0.02 * em <= raw_gap <= 0.14 * em:
                            dy = 0.0
                            if box.y0 < target.y1 + em * 0.015:
                                dy = target.y1 + min_gap - box.y0
                        else:
                            dy = max(self.p.x_height + em * 0.06, target.y1 + em * 0.03) - box.y0
                    else:
                        gap = raw_gap * 0.80 if 0.03 * em <= raw_gap <= 0.14 * em else em * 0.062
                        dy = max(cap_ref + gap, target.y1 + cap_min_gap) - box.y0
                    placed_x = None
                if placed_x is not None:
                    dx = placed_x - box.cx
                else:
                    dx = self.anchor(base, ACUTE_SHIFT, box.cy + dy) - box.cx
                return g.translated(donor.path, dx, dy), "font", f"kreska {donor.source}"
        gap, height = synth.acute_size(self.p, eff_upper)
        if eff_upper:
            cy = max(cap_ref + gap, target.y1 + cap_min_gap) + height / 2
        else:
            cy = target.y1 + gap + height / 2
        center = (self.anchor(base, ACUTE_SHIFT, cy), cy)
        return synth.acute(self.p, center, eff_upper), "rysowany", "kreska rysowana"

    def _acute(self, letter: PolishLetter):
        return self._acute_placed(letter.base, letter.upper)

    # --- kropka -----------------------------------------------------------------

    def _dot(self, letter: PolishLetter):
        base, upper = letter.base, letter.upper
        eff_upper = upper or self.p.all_caps
        target = self.p.box(base)
        center_y = None
        if eff_upper:  # kropka Ż: środek na wysokości środka kreski Ó (98 krojów)
            acute, _, _ = self._acute_placed(base, True)
            center_y = g.bounds(acute).cy
        for donor in donors.dots(self.p, eff_upper, self.skip):
            box = donor.box
            if donor.base in ("i", "j"):
                cy = center_y if eff_upper else box.cy  # kropka ż = kropka i, ta sama wysokość
            elif donor.base and (donor.base.isupper() or self.p.all_caps) == eff_upper:
                cy = box.cy  # z ė/ċ: ta sama wysokość, co u projektanta
            else:
                cy = center_y if eff_upper else target.y1 + (box.cy - box.y0) + self.p.upm * 0.06
            cx = self.anchor(base, DOT_SHIFT, cy)
            return g.translated(donor.path, cx - box.cx, cy - box.cy), "font", f"kropka {donor.source}"
        cy = center_y if eff_upper else target.y1 + self.p.upm * 0.12
        return (synth.dot(self.p, (self.anchor(base, DOT_SHIFT, cy), cy), eff_upper),
                "rysowany", "kropka rysowana")

    # --- ogonek -----------------------------------------------------------------

    @staticmethod
    def _ogonek_connected(base_path: pathops.Path, mark: pathops.Path) -> bool:
        if g.is_empty(g.intersection(base_path, mark)):
            return False
        merged = g.clean(g.union(base_path, mark))
        return len(g.contours(merged)) <= len(g.contours(base_path))

    def _fallback_right_root(self, base: str, model: synth.OgonekModel) -> tuple[float, float] | None:
        base_path = self.p.path(base)
        base_box = self.p.box(base)
        if base_box is None:
            return None
        upper = base.isupper() or self.p.all_caps
        stem = self.p.cap_stem if upper else self.p.stem
        best: tuple[float, float] | None = None
        for i in range(11):
            frac = 0.55 + 0.40 * i / 10
            x = base_box.x0 + base_box.width * frac
            spans = g.v_spans(base_path, x)
            if not spans:
                continue
            y = spans[0][0]
            if y <= base_box.y0 + 0.18 * base_box.height:
                if best is None or y < best[1] - stem * 0.1:
                    best = (x, y)
        return best

    def _place_donor_ogonek(self, donor: donors.Donor, root_x: float, root_y: float,
                            model: synth.OgonekModel) -> pathops.Path:
        box = donor.box
        top = g.band_box(donor.path, box.y1 - self.p.upm * 0.03, box.y1 + 1) or box
        dx = root_x - top.cx
        dy = root_y - box.y1
        mark = g.translated(donor.path, dx, dy)
        # mostek w górę, żeby ogonek zrósł się z literą o innym spodzie
        bridge = g.rect(top.x0 + dx, root_y - self.p.upm * 0.01,
                        top.x1 + dx, root_y + self.p.upm * model.merge)
        return g.union(mark, g.intersection(bridge, g.translated(
            g.rect(box.x0, box.y1 - self.p.upm * 0.03, box.x1, box.y1 + self.p.upm), dx, dy)))

    @cached_property
    def _hook_model(self):
        model = synth.ogonek_model(self.p)
        if not self.adaptive_marks:
            return model
        depths = [-box.y0 / self.p.upm for c in "gpqy" if (box := self.p.box(c)) and box.y0 < 0]
        if len(depths) < 2 or model is synth.OGONEK_THIN:
            return model
        # Głębokość ogonka podąża za typowym wydłużeniem dolnym danego kroju.
        return replace(model, depth=min(.23, max(.14, .84 * statistics.median(depths))))

    def _ogonek(self, letter: PolishLetter):
        base = letter.base
        base_path = self.p.path(base)
        model = self._hook_model
        root_x, root_y = synth.ogonek_root(self.p, base, model)
        if not self.drawn_ogoneks:
            for donor in donors.ogoneks(self.p, self.skip, letter.upper):
                try:
                    mark = self._place_donor_ogonek(donor, root_x, root_y, model)
                    if self._ogonek_connected(base_path, mark):
                        return mark, "font", f"ogonek {donor.source}"
                    alt_root = self._fallback_right_root(base, model)
                    if alt_root is not None:
                        alt_mark = self._place_donor_ogonek(donor, alt_root[0], alt_root[1], model)
                        if self._ogonek_connected(base_path, alt_mark):
                            return alt_mark, "font", f"ogonek {donor.source}"
                except pathops.PathOpsError:
                    continue
        mark = synth.ogonek(self.p, base, model)
        if self._ogonek_connected(base_path, mark):
            return mark, "rysowany", "ogonek rysowany"
        alt_root = self._fallback_right_root(base, model)
        if alt_root is not None:
            alt_mark = synth.ogonek(self.p, base, model, root=alt_root)
            if self._ogonek_connected(base_path, alt_mark):
                return alt_mark, "rysowany", "ogonek rysowany"
        raise ValueError(f"{letter.char}: nie udało się połączyć ogonka z literą")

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
        if self.adaptive_marks:
            if model is synth.STROKE_SANS:
                model = replace(model, center=.52, center_upper=.50, slope=.64, slope_upper=.60,
                                left=.08, thick=1.18, thick_upper=1.18)
            else:
                model = replace(model, center_upper=.50)
        return synth.stroke(self.p, base, model), "rysowany", "kreska rysowana"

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
        bx = g.bounds(mark)
        if bx is None:
            return base
        snap_x = round(bx.x0 / unit) * unit - bx.x0
        snap_y = round(bx.y0 / unit) * unit - bx.y0
        base_box = g.bounds(base)
        if base_box is not None and bx.y0 >= base_box.y1 and bx.y0 + snap_y < base_box.y1:
            import math
            snap_y = math.ceil(bx.y0 / unit) * unit - bx.y0
        snapped = g.translated(mark, snap_x, snap_y)
        box = g.bounds(snapped)
        sub = 4
        rows: dict[int, list[int]] = {}
        best_cell: tuple[int, int, int] | None = None
        for gy in range(int(box.y0 // unit) - 1, int(box.y1 // unit) + 2):
            for gx in range(int(box.x0 // unit) - 1, int(box.x1 // unit) + 2):
                center = ((gx + 0.5) * unit, (gy + 0.5) * unit)
                if base.contains(center):
                    continue
                hits = sum(snapped.contains(((gx + (i + 0.5) / sub) * unit, (gy + (j + 0.5) / sub) * unit))
                           for i in range(sub) for j in range(sub))
                if hits > 0 and (best_cell is None or hits > best_cell[0]):
                    best_cell = (hits, gx, gy)
                if hits >= sub * sub * 0.4:
                    rows.setdefault(gy, []).append(gx)
        if not rows and best_cell is not None:
            rows.setdefault(best_cell[2], []).append(best_cell[1])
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
