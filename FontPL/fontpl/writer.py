"""Zapis nowych glifów do fontu - TrueType (``glyf``) i CFF.

Poza samym konturem nowa litera musi trafić do kilku tabel, bo inaczej font
"ma znak", a gra i tak rysuje go źle:

* ``hmtx``/``vmtx`` - szerokość litery bazowej,
* ``cmap`` - do każdej tabeli unikodowej (także gdy kod wskazywał atrapę),
* kerning (GPOS PairPos i stara tabela ``kern``) - nowa litera dziedziczy pary
  litery bazowej; bez tego ``Wą`` czy ``ąj`` mają inne odstępy niż ``Wa``,
* GDEF - klasa glifu taka jak litery bazowej,
* ``OS/2`` - bit strony kodowej 1250 (Windows/GDI sprawdza go przy wyborze
  fontu dla polskiego tekstu) i bit zakresu Latin Extended-A.

``hdmx`` i ``LTSH`` trzymają dane dla każdego glifu z osobna i nie da się ich
poprawnie uzupełnić bez hintingu - usuwamy je (są opcjonalne). ``DSIG`` po
każdej zmianie jest nieważny, więc też znika.
"""

from __future__ import annotations

import copy

import pathops
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables

from .polish import ALL

MAX_GLYPHS = 65535
_KERN_MAX_PAIRS = 10920
_DROP_TABLES = ("hdmx", "LTSH", "DSIG")


class FontWriteError(Exception):
    pass


def check_writable(font: TTFont) -> None:
    if "CFF2" in font or "fvar" in font:
        raise FontWriteError("fonty zmienne (fvar/CFF2) wymagają instancji statycznej — "
                             "użyj --instancja (varLib.instancer)")
    if "glyf" not in font and "CFF " not in font:
        raise FontWriteError("font nie ma konturów (brak glyf i CFF) - to font bitmapowy")


class GlyphWriter:
    def __init__(self, font: TTFont, overwrite_unused: bool = False):
        check_writable(font)
        self.font = font
        self.overwrite_unused = overwrite_unused
        self.added: dict[str, str] = {}  # nowy glif -> glif bazowy
        self._reused: set[str] = set()
        self._mapped: bool = False

    # --- glify ----------------------------------------------------------------

    def _unicode_cmap_tables(self):
        return [t for t in self.font["cmap"].tables if t.isUnicode() and t.format not in (0, 2, 14)]

    def _protected_glyphs(self) -> set[str]:
        order = self.font.getGlyphOrder()
        protected = {".notdef", "space"} | set(self.added) | self._reused
        if order:
            protected.add(order[0])
        keep_cps = set(range(0x0250)) | {ord(c) for c in ALL}
        for table in self._unicode_cmap_tables():
            for cp, gname in table.cmap.items():
                if cp in keep_cps:
                    protected.add(gname)
        if "glyf" in self.font:
            glyf = self.font["glyf"]
            stack = [g for g in protected if g in glyf]
            while stack:
                gname = stack.pop()
                gl = glyf[gname]
                if gl.isComposite():
                    for comp in gl.components:
                        if comp.glyphName not in protected:
                            protected.add(comp.glyphName)
                            if comp.glyphName in glyf:
                                stack.append(comp.glyphName)
        return protected

    @staticmethod
    def _is_reclaimable_cp(cp: int) -> bool:
        return (0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0x10FFFF
                or 0x4E00 <= cp <= 0x9FFF or 0xF900 <= cp <= 0xFAFF)

    def _claim_reusable_slot(self) -> str | None:
        order = self.font.getGlyphOrder()
        protected = self._protected_glyphs()
        tables = self._unicode_cmap_tables()
        mapped: dict[str, list[int]] = {}
        for table in tables:
            for cp, gname in table.cmap.items():
                mapped.setdefault(gname, []).append(cp)
        for gname in reversed(order):
            if gname not in protected and gname not in mapped:
                self._reused.add(gname)
                return gname
        for gname in reversed(order):
            cps = mapped.get(gname, ())
            if gname not in protected and cps and all(self._is_reclaimable_cp(cp) for cp in cps):
                for table in tables:
                    for cp in [c for c, g in table.cmap.items() if g == gname]:
                        del table.cmap[cp]
                self._reused.add(gname)
                return gname
        return None

    def _free_name(self, wanted: str) -> str:
        if self._is_cid:
            return f"cid{self._next_cid():05d}"
        names = set(self.font.getGlyphOrder())
        name, i = wanted, 1
        while name in names:
            name, i = f"{wanted}.pl{'' if i == 1 else i}", i + 1
        return name

    @property
    def _is_cid(self) -> bool:
        return "CFF " in self.font and hasattr(self.font["CFF "].cff.topDictIndex[0], "ROS")

    def _next_cid(self) -> int:
        used = {int(n[3:]) for n in self.font.getGlyphOrder() if n.startswith("cid") and n[3:].isdigit()}
        return max(used, default=0) + 1

    def add(self, wanted_name: str, path: pathops.Path, advance: int, base_glyph: str,
            detached_mark: pathops.Path | None = None) -> str:
        order = list(self.font.getGlyphOrder())
        reused = len(order) >= MAX_GLYPHS
        if reused:
            if not self.overwrite_unused:
                raise FontWriteError("font ma już 65535 glifów - nie da się dopisać nowych "
                                     "(użyj --nadpisz-nieuzywane)")
            name = self._claim_reusable_slot()
            if name is None:
                raise FontWriteError("font ma już 65535 glifów i brak wolnych slotów do nadpisania")
        else:
            name = self._free_name(wanted_name)
        x_min = round(path.bounds[0])
        if "glyf" in self.font:
            self._add_truetype(name, path, base_glyph=base_glyph, detached_mark=detached_mark)
        else:
            self._add_cff(name, path, advance, base_glyph, overwrite=reused, detached_mark=detached_mark)
        self.font["hmtx"].metrics[name] = (int(advance), x_min)
        if "vmtx" in self.font:
            self.font["vmtx"].metrics[name] = self.font["vmtx"].metrics[base_glyph]
        if not reused:
            order.append(name)
            self.font.setGlyphOrder(order)
            if "glyf" in self.font:
                self.font["glyf"].glyphOrder = order
        self.added[name] = base_glyph
        return name

    def _add_truetype(self, name: str, path: pathops.Path, *, base_glyph: str | None = None,
                      detached_mark: pathops.Path | None = None) -> None:
        upm = self.font["head"].unitsPerEm
        pen = TTGlyphPen(None)
        if detached_mark is not None and base_glyph is not None:
            glyph_set = self.font.getGlyphSet()
            rec = DecomposingRecordingPen(glyph_set)
            glyph_set[base_glyph].draw(rec)
            rec.replay(pen)
            detached_mark.draw(Cu2QuPen(ReverseContourPen(pen), max_err=upm / 1000, reverse_direction=False))
        else:
            # pathops daje kontury zewnętrzne przeciwnie do zegara, TrueType chce zgodnie
            path.draw(Cu2QuPen(ReverseContourPen(pen), max_err=upm / 1000, reverse_direction=False))
        self.font["glyf"].glyphs[name] = pen.glyph()

    def _add_cff(self, name: str, path: pathops.Path, advance: int, base_glyph: str,
                 overwrite: bool = False, detached_mark: pathops.Path | None = None) -> None:
        cff = self.font["CFF "].cff
        top = cff.topDictIndex[0]
        strings = top.CharStrings
        if self._is_cid:
            fd_index = top.FDSelect.gidArray[strings.charStrings[base_glyph]]
            private = top.FDArray[fd_index].Private
        else:
            private = top.Private
        nominal = getattr(private, "nominalWidthX", 0)
        default = getattr(private, "defaultWidthX", 0)
        pen = T2CharStringPen(None if advance == default else advance - nominal, None)
        if detached_mark is not None:
            glyph_set = self.font.getGlyphSet()
            rec = DecomposingRecordingPen(glyph_set)
            glyph_set[base_glyph].draw(rec)
            rec.replay(pen)
            detached_mark.draw(pen)
        else:
            path.draw(pen)
        charstring = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
        if overwrite:
            gid = strings.charStrings[name]
            strings.charStringsIndex[gid] = charstring
            if self._is_cid:
                top.FDSelect.gidArray[gid] = fd_index
            return
        strings.charStringsIndex.append(charstring)
        strings.charStrings[name] = len(strings.charStringsIndex) - 1
        top.charset.append(name)
        if self._is_cid:
            top.FDSelect.gidArray.append(fd_index)
            top.CIDCount = max(getattr(top, "CIDCount", 0), int(name[3:]) + 1)

    # --- mapowanie i tabele towarzyszące ------------------------------------------

    def map(self, codepoint: int, glyph: str) -> None:
        cmap = self.font["cmap"]
        tables = [t for t in cmap.tables if t.isUnicode() and t.format not in (0, 2, 14)]
        if not tables:
            table = _unicode_cmap4(self.font)
            cmap.tables.append(table)
            tables = [table]
        for table in tables:
            table.cmap[codepoint] = glyph
        self._mapped = True

    def finish(self) -> None:
        """Kerning, GDEF i flagi OS/2 dla wszystkich dodanych glifów naraz."""
        if not self.added and not self._mapped:
            return
        for tag in _DROP_TABLES:
            if tag in self.font:
                del self.font[tag]
        if self._reused:
            _purge_glyphs(self.font, self._reused)
        if self.added:
            _inherit_gdef(self.font, self.added)
            _inherit_gpos_kerning(self.font, self.added)
            _inherit_kern_table(self.font, self.added)
        os2 = self.font.get("OS/2")
        if os2 is not None:
            os2.ulUnicodeRange1 |= 1 << 2          # Latin Extended-A
            if os2.version >= 1:
                os2.ulCodePageRange1 |= 1 << 1     # 1250 Latin 2: Eastern Europe


def _unicode_cmap4(font: TTFont):
    from fontTools.ttLib.tables._c_m_a_p import cmap_format_4

    table = cmap_format_4(4)
    table.platformID, table.platEncID, table.language = 3, 1, 0
    table.cmap = {cp: g for cp, g in (font.getBestCmap() or {}).items() if cp <= 0xFFFF}
    return table


# --- dziedziczenie po literze bazowej --------------------------------------------

def _purge_glyphs(font: TTFont, glyphs: set[str]) -> None:
    """Usuwa stare klasy GDEF i pary kerningu nadpisanych slotów przed dziedziczeniem po bazie."""
    if "GDEF" in font:
        class_def = getattr(font["GDEF"].table, "GlyphClassDef", None)
        if class_def is not None and class_def.classDefs:
            for gname in glyphs:
                class_def.classDefs.pop(gname, None)
    for sub in _pair_subtables(font):
        if sub.Format == 1:
            kept = [(gname, ps) for gname, ps in zip(sub.Coverage.glyphs, sub.PairSet, strict=True)
                    if gname not in glyphs]
            for _, ps in kept:
                ps.PairValueRecord = [r for r in ps.PairValueRecord if r.SecondGlyph not in glyphs]
                ps.PairValueCount = len(ps.PairValueRecord)
            sub.Coverage.glyphs = [gname for gname, _ in kept]
            sub.PairSet = [ps for _, ps in kept]
            sub.PairSetCount = len(sub.PairSet)
        elif sub.Format == 2:
            sub.Coverage.glyphs = [gname for gname in sub.Coverage.glyphs if gname not in glyphs]
            for cls in (sub.ClassDef1, sub.ClassDef2):
                if cls is not None and cls.classDefs:
                    for gname in glyphs:
                        cls.classDefs.pop(gname, None)
    if "kern" in font:
        for table in font["kern"].kernTables:
            pairs = getattr(table, "kernTable", None)
            if isinstance(pairs, dict):
                for key in [k for k in pairs if k[0] in glyphs or k[1] in glyphs]:
                    del pairs[key]


def _inherit_gdef(font: TTFont, added: dict[str, str]) -> None:
    if "GDEF" not in font:
        return
    class_def = getattr(font["GDEF"].table, "GlyphClassDef", None)
    if class_def is None:
        return
    for new, base in added.items():
        if base in class_def.classDefs:
            class_def.classDefs[new] = class_def.classDefs[base]


def _pair_subtables(font: TTFont):
    if "GPOS" not in font or not font["GPOS"].table.LookupList:
        return
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if lookup.LookupType == 9:
                sub = sub.ExtSubTable
            if isinstance(sub, otTables.PairPos):
                yield sub


def _inherit_gpos_kerning(font: TTFont, added: dict[str, str]) -> None:
    order = {name: i for i, name in enumerate(font.getGlyphOrder())}
    by_base: dict[str, list[str]] = {}
    for new, base in added.items():
        by_base.setdefault(base, []).append(new)

    for sub in _pair_subtables(font):
        coverage = sub.Coverage.glyphs
        if sub.Format == 1:
            sets = dict(zip(coverage, sub.PairSet, strict=True))
            # nowa litera jako PIERWSZA w parze: kopia zestawu par bazy
            for base, news in by_base.items():
                if base in sets:
                    for new in news:
                        sets[new] = _copy_pairset(sets[base])
            # nowa litera jako DRUGA w parze: dopisz rekord tam, gdzie jest baza
            for pairset in sets.values():
                extra = []
                for record in pairset.PairValueRecord:
                    for new in by_base.get(record.SecondGlyph, ()):
                        clone = _copy_record(record)
                        clone.SecondGlyph = new
                        extra.append(clone)
                if extra:
                    pairset.PairValueRecord.extend(extra)
                    pairset.PairValueRecord.sort(key=lambda r: order[r.SecondGlyph])
                    pairset.PairValueCount = len(pairset.PairValueRecord)
            glyphs = sorted(sets, key=order.__getitem__)
            sub.Coverage.glyphs = glyphs
            sub.PairSet = [sets[g] for g in glyphs]
            sub.PairSetCount = len(glyphs)
        elif sub.Format == 2:
            if sub.ClassDef1 is None:
                sub.ClassDef1 = otTables.ClassDef()
                sub.ClassDef1.classDefs = {}
            if sub.ClassDef2 is None:
                sub.ClassDef2 = otTables.ClassDef()
                sub.ClassDef2.classDefs = {}
            first, second = sub.ClassDef1.classDefs, sub.ClassDef2.classDefs
            covered = set(coverage)
            for base, news in by_base.items():
                for new in news:
                    if base in covered:
                        covered.add(new)
                        if base in first:
                            first[new] = first[base]
                    if base in second:
                        second[new] = second[base]
            sub.Coverage.glyphs = sorted(covered, key=order.__getitem__)


def _copy_pairset(pairset):
    clone = otTables.PairSet()
    clone.PairValueRecord = [_copy_record(r) for r in pairset.PairValueRecord]
    clone.PairValueCount = len(clone.PairValueRecord)
    return clone


def _copy_record(record):
    return copy.deepcopy(record)


def _inherit_kern_table(font: TTFont, added: dict[str, str]) -> None:
    if "kern" not in font:
        return
    from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0

    by_base: dict[str, list[str]] = {}
    for new, base in added.items():
        by_base.setdefault(base, []).append(new)
    extra_tables = []
    for table in list(font["kern"].kernTables):
        pairs = getattr(table, "kernTable", None)
        if not isinstance(pairs, dict):
            continue
        extra = {}
        for (left, right), value in pairs.items():
            lefts = [left] + by_base.get(left, [])
            rights = [right] + by_base.get(right, [])
            for a in lefts:
                for b in rights:
                    if (a, b) != (left, right) and (a, b) not in pairs:
                        extra[(a, b)] = value
        # podtabela formatu 0 mieści najwyżej 10920 par (limit 64 KB); nadmiar dzielimy
        room = max(_KERN_MAX_PAIRS - len(pairs), 0)
        items = list(extra.items())
        for key, value in items[:room]:
            pairs[key] = value
        overflow = items[room:]
        if overflow and font["kern"].version == 0:
            for i in range(0, len(overflow), _KERN_MAX_PAIRS):
                sub = KernTable_format_0()
                sub.version = getattr(table, "version", 0)
                sub.coverage = getattr(table, "coverage", 1)
                sub.kernTable = dict(overflow[i:i + _KERN_MAX_PAIRS])
                extra_tables.append(sub)
    font["kern"].kernTables.extend(extra_tables)
