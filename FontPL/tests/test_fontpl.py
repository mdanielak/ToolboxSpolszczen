"""Testy FontPL na syntetycznych fontach (bez fontów systemowych).

Uruchom: python -m unittest discover -s tests
"""

from __future__ import annotations

import contextlib
import dataclasses
import io
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTCollection, TTFont, newTable
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import geometry as g  # noqa: E402
from fontpl import measure  # noqa: E402
from fontpl import raster  # noqa: E402
from fontpl import render  # noqa: E402
from fontpl import synth  # noqa: E402
from fontpl.cli import main as cli_main  # noqa: E402
from fontpl.fix import Options, fix_face, fix_file  # noqa: E402
from fontpl.inspect import State, report, status  # noqa: E402
from fontpl.polish import ALL  # noqa: E402
from fontpl.profile import FontProfile  # noqa: E402
from fontpl.writer import FontWriteError  # noqa: E402

UPM = 1000
STEM = 90


def _rects(*boxes):
    return [[(x0, y0), (x0, y1), (x1, y1), (x1, y0)] for x0, y0, x1, y1 in boxes]


def _ring(x0, y0, x1, y1, t=STEM):
    """Prostokąt z otworem: obrys zgodnie z zegarem, otwór przeciwnie (TrueType)."""
    outer = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    inner = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
    return [outer, inner]


def _disc(cx, cy, r, n=48):
    """Kółko jako wielokąt."""
    return g.polygon([(cx + r * math.cos(2 * math.pi * i / n),
                       cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)])


def _band(cx, cy, r, a0, a1, width, n=24):
    """Wąski łuk - udaje szew zostawiony przez operację boolowską."""
    outer = [(cx + (r + width) * math.cos(a0 + (a1 - a0) * i / n),
              cy + (r + width) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    inner = [(cx + r * math.cos(a0 + (a1 - a0) * i / n),
              cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    return g.polygon(outer + inner[::-1])


def _join(*paths):
    """Ścieżka z wieloma konturami."""
    out = pathops.Path()
    for path in paths:
        out.addPath(path)
    return out


# proste, ale "literowe" kształty: laski, belki, oczka
SHAPES = {
    "a": _ring(60, 0, 460, 300) + _rects((370, 0, 460, 500), (60, 410, 460, 500)),
    "c": _rects((60, 0, 150, 500), (60, 0, 440, 90), (60, 410, 440, 500)),
    "e": _ring(60, 200, 460, 500) + _rects((60, 0, 150, 300), (60, 0, 440, 90)),
    "i": _rects((60, 0, 150, 500), (60, 600, 150, 690)),
    "l": _rects((60, 0, 150, 720)),
    "n": _rects((60, 0, 150, 500), (370, 0, 460, 500), (60, 410, 460, 500)),
    "o": _ring(60, 0, 460, 500),
    "s": _rects((60, 0, 440, 90), (350, 0, 440, 250), (60, 205, 440, 295),
                (60, 250, 150, 500), (60, 410, 440, 500)),
    "z": _rects((60, 0, 440, 90), (60, 410, 440, 500), (200, 90, 300, 410)),
    "A": _rects((40, 0, 130, 700), (450, 0, 540, 700), (40, 610, 540, 700), (40, 300, 540, 390)),
    "C": _rects((60, 0, 150, 700), (60, 0, 500, 90), (60, 610, 500, 700)),
    "E": _rects((60, 0, 150, 700), (60, 0, 480, 90), (60, 610, 480, 700), (60, 310, 420, 390)),
    "H": _rects((60, 0, 150, 700), (430, 0, 520, 700), (60, 310, 520, 390)),
    "L": _rects((60, 0, 150, 700), (60, 0, 460, 90)),
    "N": _rects((60, 0, 150, 700), (450, 0, 540, 700), (60, 610, 540, 700)),
    "O": _ring(60, 0, 560, 700),
    "S": _rects((60, 0, 480, 90), (390, 0, 480, 350), (60, 310, 480, 400),
                (60, 350, 150, 700), (60, 610, 480, 700)),
    "Z": _rects((60, 0, 480, 90), (60, 610, 480, 700), (220, 90, 320, 610)),
    "T": _rects((20, 610, 520, 700), (225, 0, 315, 610)),
    "v": _rects((60, 0, 400, 500)),
    "grave": [[(100, 560), (180, 560), (120, 700), (40, 700)]],
}
CHARS = {c: c for c in "aceilnoszACEHLNOSZTv"} | {"`": "grave"}
ACUTE_WEDGE = [[(250, 560), (330, 560), (420, 700), (340, 700)]]
LSLASH_BAR = [[(0, 300), (0, 380), (210, 500), (210, 420)]]


def build_font(cff: bool = False, fake_aogonek: bool = False, kerning: bool = True,
               extra: dict | None = None, override: dict | None = None, fea: str = "",
               advances: dict | None = None, fixed_pitch: bool = False, grave: bool = True,
               slant: float = 0.0, grid: int = 0, family: str = "FontPL Test") -> TTFont:
    """Font testowy. ``extra``: nazwa -> (znak, kontury); ``override``: nazwa -> kontury;
    ``slant``: pochylenie x += slant*y; ``grid``: zaokrąglenie do siatki (font pikselowy)."""
    shapes = {**SHAPES, **(override or {})}
    chars = dict(CHARS)
    if not grave:
        del shapes["grave"], chars["`"]
    for name, (char, contours) in (extra or {}).items():
        shapes[name] = contours
        chars[char] = name

    def tr(pt):
        x, y = pt[0] + slant * pt[1], pt[1]
        if grid:
            x, y = round(x / grid) * grid, round(y / grid) * grid
        return (round(x), round(y))

    shapes = {n: [[tr(p) for p in c] for c in cs] for n, cs in shapes.items()}
    order = [".notdef", "space"] + list(shapes)
    fb = FontBuilder(UPM, isTTF=not cff)
    fb.setupGlyphOrder(order)
    cmap = {ord(c): n for c, n in chars.items()} | {0x20: "space"}
    if fake_aogonek:
        cmap[ord("ą")] = "a"  # atrapa: ą narysowane jak a
    fb.setupCharacterMap(cmap)
    adv = {n: (UPM // 2 if n in (".notdef", "space") else 520 if n[0].islower() else 600)
           for n in order}
    if fixed_pitch:
        adv = dict.fromkeys(order, 600)
    adv.update(advances or {})
    if cff:
        charstrings = {}
        for name in order:
            pen = T2CharStringPen(adv[name], None)
            # CFF: obrys przeciwnie do zegara, otwory zgodnie
            for contour in shapes.get(name, []):
                pts = contour[::-1]
                pen.moveTo(pts[0])
                for pt in pts[1:]:
                    pen.lineTo(pt)
                pen.closePath()
            charstrings[name] = pen.getCharString()
        fb.setupCFF("Test-Regular", {}, charstrings, {})
        metrics = {}
        for name in order:
            xs = [x for c in shapes.get(name, []) for x, _ in c]
            metrics[name] = (adv[name], min(xs) if xs else 0)
    else:
        glyphs = {}
        for name in order:
            pen = TTGlyphPen(None)
            for contour in shapes.get(name, []):
                pen.moveTo(contour[0])
                for pt in contour[1:]:
                    pen.lineTo(pt)
                pen.closePath()
            glyphs[name] = pen.glyph()
        fb.setupGlyf(glyphs)
        metrics = {n: (adv[n], glyphs[n].xMin if hasattr(glyphs[n], "xMin") else 0) for n in order}
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-300)
    fb.setupNameTable({"familyName": family, "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-300, usWinAscent=900, usWinDescent=300,
                sxHeight=500, sCapHeight=700)
    fb.setupPost(isFixedPitch=int(fixed_pitch))
    features = ("feature kern { pos T a -80; pos a v -30; } kern;" if kerning else "") + fea
    if features:
        addOpenTypeFeaturesFromString(fb.font, features)
    buf = io.BytesIO()
    fb.save(buf)
    return TTFont(io.BytesIO(buf.getvalue()))


def roundtrip(font: TTFont) -> TTFont:
    buf = io.BytesIO()
    font.save(buf)
    return TTFont(io.BytesIO(buf.getvalue()))


def pair_value(font: TTFont, left: str, right: str) -> int | None:
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if sub.Format == 1 and left in sub.Coverage.glyphs:
                pairset = sub.PairSet[sub.Coverage.glyphs.index(left)]
                for rec in pairset.PairValueRecord:
                    if rec.SecondGlyph == right:
                        return rec.Value1.XAdvance
    return None


def class_pair_value(font: TTFont, left: str, right: str) -> int | None:
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if sub.Format == 2 and left in sub.Coverage.glyphs:
                c1 = sub.ClassDef1.classDefs.get(left, 0)
                c2 = sub.ClassDef2.classDefs.get(right, 0)
                value = sub.Class1Record[c1].Class2Record[c2].Value1
                return getattr(value, "XAdvance", 0) if value else 0
    return None


def mark_of(font: TTFont, char: str, base: str) -> g.Box | None:
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    return g.bounds(g.difference(g.glyph_path(glyphs, cmap[ord(char)]),
                                 g.glyph_path(glyphs, cmap[ord(base)])))


def sources(result) -> dict[str, str]:
    return {b.letter.char: b.source for b in result.built}


def methods(result) -> dict[str, str]:
    return {b.letter.char: b.method for b in result.built}


class FixTests(unittest.TestCase):
    def check_complete(self, font: TTFont) -> None:
        font = roundtrip(font)
        self.assertEqual([s.char for s in report(font) if not s.ok], [])
        cmap = font.getBestCmap()
        for char, base in (("ą", "a"), ("Ł", "L"), ("ż", "z")):
            self.assertEqual(font["hmtx"][cmap[ord(char)]][0], font["hmtx"][cmap[ord(base)]][0],
                             f"{char}: szerokość musi być jak {base}")

    def test_truetype_gets_all_18_letters_with_base_widths(self):
        font = build_font()
        result = fix_face(font, Options(twin_dirs=None))
        self.assertEqual("".join(b.letter.char for b in result.built), ALL)
        self.check_complete(font)

    def test_cff_font_is_supported(self):
        font = build_font(cff=True)
        fix_face(font, Options(twin_dirs=None))
        self.assertIn("CFF ", font)
        self.check_complete(font)

    def test_fake_mapping_is_detected_and_replaced_without_touching_base(self):
        font = build_font(fake_aogonek=True)
        self.assertEqual(status(font, "ą").state, State.CLONE)
        a_before = g.bounds(g.glyph_path(font.getGlyphSet(), "a"))
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        self.assertTrue(status(font, "ą").ok)
        self.assertEqual(font.getBestCmap()[ord("a")], "a")
        self.assertEqual(g.bounds(g.glyph_path(font.getGlyphSet(), "a")), a_before)

    def test_marks_sit_where_they_belong(self):
        font = build_font()
        fix_face(font, Options(twin_dirs=None))
        self.assertGreater(mark_of(font, "ć", "c").y0, 500)     # kreska nad literą
        self.assertLess(mark_of(font, "ą", "a").y0, -100)       # ogonek pod linią bazową
        self.assertGreater(mark_of(font, "ą", "a").cx, 260)     # po prawej stronie litery
        dot = mark_of(font, "ż", "z")
        self.assertAlmostEqual(dot.cy, 645, delta=5)            # kropka ż = kropka i
        bar = mark_of(font, "ł", "l")
        self.assertTrue(bar.y0 < 720 * 0.6 < bar.y1 + 60)        # kreska ł w połowie wysokości

    def test_file_roundtrip_and_nothing_to_do(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "t.ttf", Path(tmp) / "out" / "t.ttf"
            build_font().save(str(src))
            fix_file(src, dst, Options(twin_dirs=None))
            again = fix_file(dst, Path(tmp) / "again.ttf", Options(twin_dirs=None))
            self.assertFalse(any(r.changed for r in again))
            self.assertFalse((Path(tmp) / "again.ttf").exists())

    def test_variable_font_is_refused(self):
        font = build_font()
        font["fvar"] = newTable("fvar")
        with self.assertRaises(FontWriteError):
            fix_face(font, Options(twin_dirs=None))


class DonorTests(unittest.TestCase):
    """Skąd bierze się znak: z tego fontu, zanim cokolwiek zostanie narysowane."""

    def test_acute_cut_from_eacute(self):
        font = build_font(extra={"eacute": ("é", SHAPES["e"] + ACUTE_WEDGE)})
        result = fix_face(font, Options(chars="ćń", twin_dirs=None))
        self.assertEqual(sources(result), {"ć": "kreska z é", "ń": "kreska z é"})
        # kształt kreski przeniesiony 1:1 (to ta sama kreska projektanta)
        mark = mark_of(roundtrip(font), "ć", "c")
        self.assertAlmostEqual(mark.width, 170, delta=2)
        self.assertAlmostEqual(mark.height, 140, delta=2)
        self.assertAlmostEqual(mark.y0, 560, delta=2)  # ta sama wysokość, co w é

    def test_mirrored_grave_when_no_acute(self):
        result = fix_face(build_font(), Options(chars="ó", twin_dirs=None))
        self.assertEqual(sources(result), {"ó": "kreska lustro U+0060"})

    def test_drawn_acute_when_font_has_nothing(self):
        result = fix_face(build_font(grave=False), Options(chars="óÓ", twin_dirs=None))
        self.assertEqual(methods(result), {"ó": "rysowany", "Ó": "rysowany"})

    def test_dot_from_i_tittle(self):
        result = fix_face(build_font(), Options(chars="ż", twin_dirs=None))
        self.assertEqual(sources(result), {"ż": "kropka kropka znad i"})

    def test_stroke_from_other_case(self):
        font = build_font(extra={"lslash": ("ł", SHAPES["l"] + LSLASH_BAR)})
        result = fix_face(font, Options(chars="Ł", twin_dirs=None))
        self.assertEqual(sources(result), {"Ł": "kreska z ł"})

    def test_ogonek_prefers_same_case_donor(self):
        big = SHAPES["A"] + [[(450, 10), (540, 10), (540, -260), (450, -260)]]
        small = SHAPES["a"] + [[(380, 10), (460, 10), (460, -120), (380, -120)]]
        font = build_font(extra={"Aogonek": ("Ą", big), "aogonek": ("ą", small)})
        result = fix_face(font, Options(chars="Ę", twin_dirs=None))
        self.assertEqual(sources(result), {"Ę": "ogonek z Ą"})
        self.assertLess(mark_of(roundtrip(font), "Ę", "E").y0, -250)


class StyleTests(unittest.TestCase):
    def test_italic_acute_follows_slant(self):
        """Kursywa = pochylona wersja prostego kroju: kreska ma się przesunąć
        dokładnie o pochylenie na swojej wysokości, nie o pochylenie od zera."""
        slant = 0.2
        upright, italic = build_font(grave=False), build_font(grave=False, slant=slant)
        fix_face(upright, Options(chars="ć", twin_dirs=None))
        fix_face(italic, Options(chars="ć", twin_dirs=None))
        self.assertAlmostEqual(FontProfile(italic).slant, slant, delta=0.01)
        up, it = mark_of(upright, "ć", "c"), mark_of(italic, "ć", "c")
        self.assertAlmostEqual(it.cx, up.cx + slant * up.cy, delta=0.03 * UPM)

    def test_italic_ogonek_grows_out_of_letter(self):
        font = build_font(slant=0.2)
        fix_face(font, Options(chars="ąę", twin_dirs=None))
        font = roundtrip(font)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        for char, base in (("ą", "a"), ("ę", "e")):
            ours = g.glyph_path(glyphs, cmap[ord(char)])
            plain = g.glyph_path(glyphs, cmap[ord(base)])
            self.assertEqual(len(g.contours(ours)), len(g.contours(plain)), f"{char}: ogonek odklejony")
            self.assertLess(g.bounds(ours).y0, -100)

    def test_pixel_font_marks_on_grid_and_base_untouched(self):
        font = build_font(grid=50)
        profile = FontProfile(font)
        self.assertEqual(profile.pixel_unit, 50)
        fix_face(font, Options(twin_dirs=None))
        font = roundtrip(font)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        for char, base in (("ą", "a"), ("ć", "c"), ("ż", "z"), ("ł", "l"), ("Ó", "O")):
            ours = g.glyph_path(glyphs, cmap[ord(char)])
            plain = g.glyph_path(glyphs, cmap[ord(base)])
            for verb, pts in ours.segments:
                for x, y in pts:
                    self.assertEqual((x % 50, y % 50), (0, 0), f"{char}: punkt poza siatką")
            self.assertTrue(g.is_empty(g.difference(plain, ours)), f"{char}: zmieniona litera bazowa")
            self.assertFalse(g.is_empty(g.difference(ours, plain)), f"{char}: brak znaku")

    def test_lslash_keeps_width_of_base_letter(self):
        """``ł`` ma szerokość litery bazowej - projektanci też tak robią (59 z 98).

        Kreska może wystawać w lewo od ``l`` (mediana 32 jednostki) i to jest
        zamysł projektanta, nie błąd: poszerzanie komórki przesuwałoby całą
        literę bazową i rozbijało zgodność z oryginałem.
        """
        font = build_font(advances={"l": 210})
        fix_face(font, Options(chars="ł", twin_dirs=None))
        font = roundtrip(font)
        name = font.getBestCmap()[ord("ł")]
        self.assertEqual(font["hmtx"][name][0], 210)

        mono = build_font(fixed_pitch=True, override={"l": _rects((255, 0, 345, 720))})
        fix_face(mono, Options(chars="ł", twin_dirs=None))
        self.assertEqual(mono["hmtx"][mono.getBestCmap()[ord("ł")]][0], 600)


class TwinTests(unittest.TestCase):
    TAIL = [[(380, 10), (460, 10), (460, -200), (380, -200)]]

    def _fix_with_twin(self, twin: TTFont) -> tuple:
        with tempfile.TemporaryDirectory() as tmp:
            twin.save(str(Path(tmp) / "twin.ttf"))
            font = build_font()
            result = fix_face(font, Options(chars="ą", twin_dirs=(tmp,)))
        return font, result

    def test_full_version_of_same_face_is_used(self):
        twin = build_font(extra={"aogonek": ("ą", SHAPES["a"] + self.TAIL)})
        font, result = self._fix_with_twin(twin)
        self.assertEqual(methods(result), {"ą": "bliźniak"})
        self.assertAlmostEqual(mark_of(roundtrip(font), "ą", "a").y0, -200, delta=1)

    def test_different_drawing_of_base_is_not_mixed_in(self):
        other_a = _ring(60, 0, 400, 300) + _rects((310, 0, 400, 500), (60, 410, 400, 500))
        twin = build_font(override={"a": other_a},
                          extra={"aogonek": ("ą", other_a + self.TAIL)})
        _, result = self._fix_with_twin(twin)
        self.assertNotEqual(methods(result)["ą"], "bliźniak")


class WriterTests(unittest.TestCase):
    def test_new_letters_inherit_kerning_of_base(self):
        font = build_font()
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        new = font.getBestCmap()[ord("ą")]
        self.assertEqual(pair_value(font, "T", new), pair_value(font, "T", "a"))
        self.assertEqual(pair_value(font, new, "v"), pair_value(font, "a", "v"))

    def test_class_kerning_gdef_and_codepage(self):
        fea = ("feature kern { @L = [T a]; @R = [a v]; pos @L @R -50; } kern;"
               "table GDEF { GlyphClassDef [a c e i l n o s z A C E H L N O S Z T v],,,; } GDEF;")
        font = build_font(kerning=False, fea=fea)
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        new = font.getBestCmap()[ord("ą")]
        self.assertEqual(class_pair_value(font, "T", new), -50)
        self.assertEqual(class_pair_value(font, new, "v"), -50)
        self.assertEqual(font["GDEF"].table.GlyphClassDef.classDefs[new], 1)
        self.assertTrue(font["OS/2"].ulCodePageRange1 & (1 << 1))

    def test_legacy_kern_table(self):
        from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0

        font = build_font(kerning=False)
        kern = newTable("kern")
        kern.version = 0
        sub = KernTable_format_0()
        sub.version, sub.coverage, sub.kernTable = 0, 1, {("T", "a"): -70}
        kern.kernTables = [sub]
        font["kern"] = kern
        font = roundtrip(font)
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        new = font.getBestCmap()[ord("ą")]
        self.assertEqual(font["kern"].kernTables[0].kernTable[("T", new)], -70)

    def test_collection_and_woff(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            collection = TTCollection()
            collection.fonts = [build_font(), build_font(cff=True)]
            collection.save(str(tmp / "c.ttc"))
            results = fix_file(tmp / "c.ttc", tmp / "out.ttc", Options(twin_dirs=None))
            self.assertEqual(len(results), 2)
            for face in TTCollection(str(tmp / "out.ttc")).fonts:
                self.assertTrue(all(s.ok for s in report(face)))

            woff = build_font()
            woff.flavor = "woff"
            woff.save(str(tmp / "w.woff"))
            fix_file(tmp / "w.woff", tmp / "out.woff", Options(twin_dirs=None))
            again = TTFont(str(tmp / "out.woff"))
            self.assertEqual(again.flavor, "woff")
            self.assertTrue(all(s.ok for s in report(again)))


class GeometryTests(unittest.TestCase):
    def test_slivers_are_dropped_but_real_holes_kept(self):
        path = g.union(g.rect(0, 0, 500, 500))
        holes = g.difference(path, g.union(g.rect(100, 100, 400, 400), g.rect(450, 450, 451, 451)))
        self.assertEqual(len(list(holes.contours)), 3)
        cleaned = g.drop_slivers(holes, 4)
        self.assertEqual(len(list(cleaned.contours)), 2)
        self.assertAlmostEqual(g.area(cleaned), 500 * 500 - 300 * 300, delta=1)

    def test_iou_survives_thin_sliver(self):
        """Wąski szew nie może zepsuć miary - union skia potrafi zapadać się do zera.

        Odjęcie znaku od litery bazowej zostawia pasek wzdłuż wspólnej
        krawędzi (``C059 Bold``: kontur o polu 26 przy wypełnieniu 0,01).
        Bez oczyszczenia operandów ``union`` zwraca wtedy wynik rzędu
        jednostek zamiast pola znaku, a ``iou`` wychodzi rzędu setek.
        """
        blob = _disc(200, 200, 120)
        other = _disc(240, 210, 120)
        seam = _band(200, 340, 60, 0.0, 1.2, 1.0)
        with_seam = _join(blob, seam)
        value = g.iou(with_seam, other)
        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)
        # smugi nie zmieniają miary
        self.assertAlmostEqual(value, g.iou(blob, other), delta=0.02)

    def test_drop_thin_keeps_the_main_shape_and_drops_the_seam(self):
        blob = _disc(200, 200, 120)
        seam = _band(200, 340, 60, 0.0, 1.2, 1.0)
        path = _join(blob, seam)
        cleaned = g.drop_thin(path)
        self.assertEqual(len(list(cleaned.contours)), 1)
        self.assertAlmostEqual(g.area(cleaned), g.area(blob), delta=1)


class RenderTests(unittest.TestCase):
    def test_distance_transform_matches_brute_force(self):
        rng = np.random.default_rng(0)
        inside = rng.random((37, 41)) > 0.93
        ys, xs = np.nonzero(inside)
        yy, xx = np.mgrid[0:37, 0:41]
        brute = np.min((yy[..., None] - ys) ** 2 + (xx[..., None] - xs) ** 2, axis=-1)
        np.testing.assert_array_equal(render._edt_sq(inside), brute)
        windowed = render._edt_sq(inside, limit=4)
        near = brute <= 16
        np.testing.assert_array_equal(windowed[near], brute[near])
        self.assertTrue(np.all(windowed[~near] >= brute[~near]))

    def test_sdf_convention(self):
        cov = np.zeros((40, 40), dtype=np.float32)
        cov[10:30, 10:30] = 1
        field = render.sdf(cov, spread=4)
        self.assertEqual(field[20, 20], 1.0)
        self.assertEqual(field[0, 0], 0.0)
        self.assertAlmostEqual(float(field[20, 10]), 0.5 + 0.5 / 8, delta=1e-6)  # pierwszy piksel w środku
        self.assertAlmostEqual(float(field[20, 9]), 0.5 - 0.5 / 8, delta=1e-6)   # pierwszy na zewnątrz

    def test_preview_and_glyph_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            build_font().save(str(tmp / "t.ttf"))
            fix_file(tmp / "t.ttf", tmp / "pl.ttf", Options(twin_dirs=None))
            png = render.preview(tmp / "pl.ttf", tmp / "p.png", before=tmp / "t.ttf")
            with Image.open(png) as img:
                self.assertGreaterEqual(img.width, 800)

            glyphs = render.export_glyphs(tmp / "pl.ttf", tmp / "sdf", 32, "ąa", sdf_spread=4)
            self.assertEqual([x.char for x in glyphs], ["ą", "a"])
            meta = json.loads((tmp / "sdf" / "glyphs.json").read_text("utf-8"))
            self.assertEqual(meta["sdf_spread"], 4)
            with Image.open(tmp / "sdf" / glyphs[0].file) as im:
                img = np.asarray(im)
            self.assertEqual(img.shape, (glyphs[0].height, glyphs[0].width))
            self.assertEqual(int(img[0, 0]), 0)  # margines = pole na zewnątrz

            # znak, którego font nie ma, nie trafia do atlasu jako .notdef
            skipped = render.export_glyphs(tmp / "t.ttf", tmp / "raw", 32, "ąa")
            self.assertEqual([x.char for x in skipped], ["a"])


class CliTests(unittest.TestCase):
    def run_cli(self, *argv) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli_main(list(argv))
        return code, out.getvalue()

    def test_check_fix_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "t.ttf"
            build_font().save(str(src))
            code, out = self.run_cli("sprawdz", str(src))
            self.assertEqual(code, 3)
            self.assertIn("NIE", out)
            code, out = self.run_cli("napraw", str(src), "-o", str(Path(tmp) / "pl"),
                                     "--bez-blizniaka", "--podglad")
            self.assertEqual(code, 0, out)
            self.assertIn("NAPRAWA", out)
            self.assertTrue((Path(tmp) / "pl" / "t.png").exists())
            code, out = self.run_cli("sprawdz", str(Path(tmp) / "pl" / "t.ttf"))
            self.assertEqual(code, 0, out)


class ModelSelectionTests(unittest.TestCase):
    """Dobór modelu znaku: szeryfowość decyduje, pochylenie tylko przechyla."""

    FOOTED_T = _rects((20, 610, 520, 700), (225, 0, 315, 610), (170, 0, 370, 70))

    def test_serif_detector_looks_at_the_foot_of_the_letter(self):
        plain = FontProfile(build_font())
        serif = FontProfile(build_font(override={"T": self.FOOTED_T}))
        self.assertFalse(plain.serif)
        self.assertTrue(serif.serif)

    def test_serif_detector_works_for_slanted_fonts_too(self):
        oblique = FontProfile(build_font(slant=0.2))
        italic_serif = FontProfile(build_font(slant=0.2, override={"T": self.FOOTED_T}))
        self.assertFalse(oblique.serif)
        self.assertTrue(italic_serif.serif)

    def test_ogonek_model_follows_serif_not_slant(self):
        oblique = FontProfile(build_font(slant=0.2))
        italic_serif = FontProfile(build_font(slant=0.2, override={"T": self.FOOTED_T}))
        self.assertIs(synth.ogonek_model(oblique), synth.OGONEK)
        self.assertIs(synth.ogonek_model(italic_serif), synth.OGONEK_ITALIC)
        self.assertIs(synth.stroke_model(oblique), synth.STROKE_SANS)
        self.assertIs(synth.stroke_model(italic_serif), synth.STROKE_ITALIC)

    def test_hook_extends_the_ogonek_to_the_right(self):
        profile = FontProfile(build_font(slant=0.2))
        plain = synth.ogonek(profile, "a", synth.OGONEK_ITALIC)
        hooked = synth.ogonek(profile, "a",
                              dataclasses.replace(synth.OGONEK_ITALIC, hook_len=0.25,
                                                  hook_rise=0.4, hook_thick=0.6, hook_tip=0.3))
        self.assertGreater(g.bounds(hooked).x1, g.bounds(plain).x1)
        self.assertGreater(g.bounds(hooked).width, g.bounds(plain).width)


class RasterAndMeasureTests(unittest.TestCase):
    def test_accent_mode_keeps_donors_but_drops_the_ogonek_acute(self):
        chars = {chr(c) for c in measure.subset_codes("latin1", keep_accents=True)}
        self.assertIn("é", chars)      # dawca kreski zostaje
        self.assertNotIn("ó", chars)   # ale ó trzeba zbudować z innego dawcy
        self.assertNotIn("Ó", chars)
        self.assertEqual(set(measure.subset_codes("ascii")), set(range(0x20, 0x7F)))

    def test_raster_metric_sees_the_mark_only(self):
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects((300, -200, 400, -60)))})
        data = raster.font_bytes(font)
        mark = raster.mark_mask(data, "ą", "a")
        full = raster.render_mask(data, "ą")
        self.assertTrue(mark.any())
        self.assertLess(int(mark.sum()), int(full.sum()))
        self.assertAlmostEqual(raster.raster_iou(mark, mark), 1.0)
        self.assertLess(raster.raster_iou(mark, raster.mark_mask(data, "o", "o")), 1.0)

    def test_raster_frame_does_not_clip_the_ogonek(self):
        """Ogonek poniżej linii bazowej musi zmieścić się w ramce.

        Bez kotwiczenia do linii bazowej ramka ucinała ogonek i ``ą``
        renderowało się piksel w piksel jak ``a`` (pusta maska znaku).
        """
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects((250, -300, 380, -120)))})
        data = raster.font_bytes(font)
        mark = raster.mark_mask(data, "ą", "a")
        self.assertTrue(mark.any())
        self.assertGreater(int(mark.sum()), 20)

    def test_raster_and_vector_metrics_agree(self):
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects((300, -200, 400, -60)))})
        test, cases = measure.measure(font, "ascii", chars="ą")
        self.assertEqual(len(cases), 1)
        case = cases[0]
        ref_data, our_data = raster.font_bytes(font), raster.font_bytes(test)
        pixel = raster.raster_iou(
            raster.mark_mask(our_data, "ą", "a"), raster.mark_mask(ref_data, "ą", "a"))
        self.assertAlmostEqual(pixel, case.iou_mark, delta=0.25)


class BandMeasureTests(unittest.TestCase):
    """Miarę w paśmie optymalizuje kalibracja - musi być ciągła.

    Bez niej wynik skacze o 0,1 przy zmianie parametru o 0,004: dwa
    praktycznie identyczne modele dawały 0,344 i 0,453.
    """
    def test_band_measure_is_continuous_in_the_model_parameters(self):
        profile = FontProfile(build_font())
        model = synth.OGONEK
        scores = []
        for attach in (0.60, 0.604, 0.608):
            changed = dataclasses.replace(model, attach_a=attach)
            drawn = synth.ogonek(profile, "a", changed)
            real = g.difference(profile.path("a"), profile.path("a"))
            scores.append(measure.band_iou(drawn, g.difference(drawn, real)))
        self.assertLess(max(scores) - min(scores), 0.05,
                        f"miara w paśmie skacze: {scores}")

    def test_band_measure_ignores_the_part_above_the_letter(self):
        """Dodanie tuszu wysoko nad literą nie zmienia miary znaku."""
        profile = FontProfile(build_font())
        drawn = synth.ogonek(profile, "a", synth.OGONEK)
        real = g.difference(drawn, g.rect(0, 0, 10, 10))
        low = measure.band_iou(drawn, real)
        high = measure.band_iou(g.union(drawn, g.rect(0, 900, 100, 950)), real)
        self.assertAlmostEqual(low, high, delta=0.02)


class SeamTests(unittest.TestCase):
    """Suma litery bazowej i znaku nie może zostawiać skrzepek.

    Skrzepka na styku konturów psuje nie tylko wygląd, ale i pomiar: przy
    ``union`` skia gubi wtedy pole, a IoU wychodzi większe od 1. Skrzepki
    pojawiały się, gdy font był otwarty ponownie (z cache korpusu) zamiast
    odczytany ze skanu - wtedy tabela ``glyf`` nie była rozładowana.
    """

    OGONEK_BOX = (300, -200, 400, -60)

    def test_built_letter_has_no_seam_slivers(self):
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects(self.OGONEK_BOX))})
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        ours = g.glyph_path(glyphs, cmap[ord("ą")])
        base = g.glyph_path(glyphs, cmap[ord("a")])
        mark = g.difference(ours, base)
        wanted = (self.OGONEK_BOX[2] - self.OGONEK_BOX[0]) * (self.OGONEK_BOX[3] - self.OGONEK_BOX[1])
        self.assertLessEqual(len(list(mark.contours)), 2, "znak ma fragmenty litery bazowej")
        self.assertLessEqual(g.area(mark), wanted * 1.1,
                             "znak jest większy niż narysowany - skrzepki na styku")

    def test_glyph_shape_does_not_depend_on_font_state(self):
        """Kontury glifu nie zależą od tego, czy font był wcześniej zdiagnozowany."""
        font = build_font()
        cmap = font.getBestCmap()
        before = g.glyph_path(font.getGlyphSet(), cmap[ord("a")])
        report(font, ALL)
        after = g.glyph_path(font.getGlyphSet(), cmap[ord("a")])
        self.assertEqual(len(list(before.contours)), len(list(after.contours)))
        self.assertAlmostEqual(g.area(before), g.area(after), delta=1.0)


if __name__ == "__main__":
    unittest.main()
