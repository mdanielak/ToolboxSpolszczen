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
from fontpl import coverage as cov
from fontpl import geometry as g
from fontpl import (
    measure,
    raster,
    render,
    synth,
    tmp_atlas,
)
from fontpl.cli import main as cli_main
from fontpl.fix import Options, fix_face, fix_file
from fontpl.inspect import State, report, status
from fontpl.measure import MarkTarget
from fontpl.polish import ALL
from fontpl.profile import FontProfile
from fontpl.writer import FontWriteError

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
    def test_adaptive_stroke_requires_opt_in(self):
        def stroke(**kwargs):
            result = fix_face(build_font(), Options(chars="Ł", twin_dirs=None, **kwargs))
            return list(result.built[0].path.segments)

        self.assertEqual(stroke(), stroke(adaptive_marks=False))
        self.assertNotEqual(stroke(), stroke(adaptive_marks=True))

    def test_detached_ogonek_is_rejected(self):
        from unittest.mock import patch
        with patch("fontpl.compose.Composer._ogonek_connected", return_value=False):
            with self.assertRaisesRegex(ValueError, "połączyć ogonka"):
                fix_face(build_font(), Options(chars="ą", twin_dirs=None))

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
            for _verb, pts in ours.segments:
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

    def test_fix_refuses_to_overwrite_original_or_merge_same_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for sub in ("a", "b"):
                (base / sub).mkdir()
                build_font().save(str(base / sub / "X.ttf"))
            original = (base / "a" / "X.ttf").read_bytes()
            code, out = self.run_cli("napraw", str(base / "a" / "X.ttf"), "-o", str(base / "a"), "--bez-blizniaka")
            self.assertEqual(code, 1, out)
            self.assertIn("nadpisałby oryginał", out)
            self.assertEqual((base / "a" / "X.ttf").read_bytes(), original)
            code, out = self.run_cli("napraw", str(base / "a"), str(base / "b"), "-o", str(base / "out"),
                                     "--bez-blizniaka")
            self.assertEqual(code, 1, out)
            self.assertIn("ten sam plik", out)
            self.assertFalse((base / "out").exists())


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


class CoverageTests(unittest.TestCase):
    """Miara na pokryciu siatki: pola bez geometrii boolowskiej."""

    def cover(self, path, step=1.0):
        grid = cov.Grid.around([path.bounds], step, 3 * step)
        return cov.coverage(cov.path_edges(path), grid), grid

    def test_area_is_exact_for_off_grid_rectangle(self):
        c, _ = self.cover(g.rect(10.3, 20.7, 110.3, 70.7))
        self.assertAlmostEqual(c.sum(), 100 * 50, delta=0.5)

    def test_area_of_disc_and_ring(self):
        disc = _disc(200, 200, 150)
        c, grid = self.cover(disc)
        self.assertAlmostEqual(c.sum(), g.area(disc), delta=g.area(disc) * 0.002)
        ring = g.difference(disc, _disc(200, 200, 80))
        c, _ = self.cover(ring)
        self.assertAlmostEqual(c.sum(), g.area(ring), delta=g.area(ring) * 0.003)

    def test_overlapping_shapes_sum_like_union(self):
        a, b = g.rect(0, 0, 100, 100), _disc(100, 100, 60)
        grid = cov.Grid.around([a.bounds, b.bounds], 1.0, 3)
        both = cov.coverage(np.vstack([cov.path_edges(a), cov.path_edges(b)]), grid)
        self.assertAlmostEqual(both.sum(), g.area(g.union(a, b)), delta=30)

    def test_subtracting_the_base_leaves_no_seam(self):
        """Wspólne krawędzie litery i znaku znoszą się - zostaje dokładnie znak."""
        base = g.rect(0, 0, 300, 500)
        mark = g.rect(200, -150, 260, 10)       # wchodzi 10 jednostek w literę
        letter = g.union(base, mark)
        grid = cov.Grid.around([letter.bounds], 1.0, 3)
        only = cov.minus(cov.coverage(cov.path_edges(letter), grid),
                         cov.coverage(cov.path_edges(base), grid))
        self.assertAlmostEqual(only.sum(), 60 * 150, delta=1.0)

    def test_iou_of_identical_and_shifted_shapes(self):
        a = g.rect(0, 0, 100, 100)
        grid = cov.Grid.around([(0, 0, 200, 100)], 1.0, 2)
        ca = cov.coverage(cov.path_edges(a), grid)
        cb = cov.coverage(cov.path_edges(g.translated(a, 50, 0)), grid)
        self.assertAlmostEqual(cov.iou(ca, ca), 1.0)
        self.assertAlmostEqual(cov.iou(ca, cb), 50 / 150, delta=0.01)

    def test_vector_iou_never_exceeds_one(self):
        a = g.rect(0, 0, 100, 100)
        self.assertLessEqual(g.iou(a, g.translated(a, 0.3, 0)), 1.0)
        self.assertAlmostEqual(g.iou(a, a), 1.0)


class MeasureTests(unittest.TestCase):
    def test_same_letter_scores_one_everywhere(self):
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects((300, -200, 400, -60)))})
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        real = cov.glyph_edges(glyphs, cmap[ord("ą")])
        base = cov.glyph_edges(glyphs, cmap[ord("a")])
        s = measure.compare(real, base, real, UPM)
        self.assertAlmostEqual(s.letter, 1.0)
        self.assertAlmostEqual(s.mark, 1.0)
        self.assertAlmostEqual(s.band, 1.0)
        self.assertAlmostEqual(s.dx, 0.0)

    def test_band_ignores_ink_far_from_the_mark(self):
        """Tusz wysoko nad literą zmienia IoU litery, ale nie IoU w pasie znaku."""
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects((300, -200, 400, -60)))})
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        real = cov.glyph_edges(glyphs, cmap[ord("ą")])
        base = cov.glyph_edges(glyphs, cmap[ord("a")])
        noisy = np.vstack([real, cov.path_edges(g.rect(0, 900, 100, 950))])
        s = measure.compare(real, base, noisy, UPM)
        self.assertLess(s.letter, 1.0)
        self.assertAlmostEqual(s.band, 1.0)
        self.assertLess(s.mark, 1.0)  # dodatkowy tusz nie jest literą bazową - to część znaku

    def test_mark_target_is_continuous_in_the_model_parameters(self):
        """Kalibracja optymalizuje ``MarkTarget`` - mała zmiana parametru, mała zmiana wyniku.

        Stara miara (``difference`` w skia-pathops) skakała o 0,1 przy zmianie
        parametru o 0,004.
        """
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects((300, -200, 400, -60)))})
        profile = FontProfile(font)
        glyphs = font.getGlyphSet()
        target = MarkTarget(cov.glyph_edges(glyphs, profile.glyph_name("ą")),
                            cov.glyph_edges(glyphs, profile.glyph_name("a")), UPM)
        scores = [target.score(synth.ogonek(profile, "a",
                                            dataclasses.replace(synth.OGONEK, attach_a=k)))
                  for k in np.linspace(0.60, 0.62, 6)]
        steps = np.abs(np.diff(scores))
        self.assertLess(steps.max(), 0.01, f"miara skacze: {scores}")
        self.assertGreater(max(scores), 0.0)

    def test_mark_target_ignores_the_part_hidden_in_the_letter(self):
        """Część znaku schowana w literze ani nie pomaga, ani nie szkodzi."""
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects((300, -200, 400, 0)))})
        profile = FontProfile(font)
        glyphs = font.getGlyphSet()
        target = MarkTarget(cov.glyph_edges(glyphs, profile.glyph_name("ą")),
                            cov.glyph_edges(glyphs, profile.glyph_name("a")), UPM)
        exact = target.score(g.rect(300, -200, 400, 0))
        hidden = target.score(g.rect(300, -200, 400, 40))   # 40 jednostek w literze
        self.assertAlmostEqual(exact, 1.0, delta=0.01)
        self.assertAlmostEqual(hidden, exact, delta=0.01)


class SeamTests(unittest.TestCase):
    """Suma litery bazowej i znaku nie może zostawiać skrzepek.

    Skrzepka na styku konturów psuje nie tylko wygląd, ale i pomiar: przy
    ``union`` skia gubi wtedy pole, a IoU wychodzi większe od 1. Skrzepki
    pojawiały się, gdy font był otwarty ponownie (z cache korpusu) zamiast
    odczytany ze skanu - wtedy tabela ``glyf`` nie była rozładowana.
    """

    OGONEK_BOX = (300, -180, 400, 10)

    def test_built_letter_has_no_seam_slivers(self):
        font = build_font(extra={"aogonek": ("ą", SHAPES["a"] + _rects(self.OGONEK_BOX))})
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        ours = g.glyph_path(glyphs, cmap[ord("ą")])
        base = g.glyph_path(glyphs, cmap[ord("a")])
        mark = g.difference(ours, base)
        wanted = (self.OGONEK_BOX[2] - self.OGONEK_BOX[0]) * (0 - self.OGONEK_BOX[1])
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


class TmpAtlasTests(unittest.TestCase):
    """Statyczny atlas TMP: kafelki, pakowanie, rozrost, kerning - bez Unity."""

    def asset(self, w=256, h=256, pad=5, free=None):
        return {"m_Name": "Test SDF", "m_AtlasWidth": w, "m_AtlasHeight": h, "m_AtlasPadding": pad,
                "m_AtlasRenderMode": 4165, "m_FaceInfo": {"m_PointSize": 40.0, "m_AscentLine": 36.0,
                                                          "m_DescentLine": -10.0},
                "m_GlyphTable": [{"m_Index": 1, "m_Metrics": {"m_Width": 20.0, "m_Height": 12.0,
                                                               "m_HorizontalBearingX": 1.0,
                                                               "m_HorizontalBearingY": 12.0,
                                                               "m_HorizontalAdvance": 22.0},
                                  "m_GlyphRect": {"m_X": 5, "m_Y": 5, "m_Width": 20, "m_Height": 12},
                                  "m_Scale": 1.0, "m_AtlasIndex": 0, "m_ClassDefinitionType": 0}],
                "m_CharacterTable": [{"m_ElementType": 1, "m_Unicode": ord("a"), "m_GlyphIndex": 1,
                                      "m_Scale": 1.0}],
                "m_UsedGlyphRects": [{"m_X": 0, "m_Y": 0, "m_Width": 30, "m_Height": 22}],
                "m_FreeGlyphRects": free if free is not None else
                [{"m_X": 30, "m_Y": 0, "m_Width": w - 30, "m_Height": h},
                 {"m_X": 0, "m_Y": 22, "m_Width": w, "m_Height": h - 22}],
                "m_FontFeatureTable": {"m_GlyphPairAdjustmentRecords": [{
                    "m_FirstAdjustmentRecord": {"m_GlyphIndex": 1, "m_GlyphValueRecord": {"m_XAdvance": -2.0}},
                    "m_SecondAdjustmentRecord": {"m_GlyphIndex": 1, "m_GlyphValueRecord": {"m_XAdvance": 0.0}},
                    "m_FeatureLookupFlags": 0}]}}

    @staticmethod
    def polish_font():
        font = build_font()
        fix_face(font, Options(chars="ąę", twin_dirs=None))
        return roundtrip(font)

    def atlas(self, t):
        img = np.zeros((t["m_AtlasHeight"], t["m_AtlasWidth"]), dtype=np.uint8)
        img[-22:, :30] = 200   # glif "a" w lewym dolnym rogu (Y od dołu)
        return img

    def test_tiles_follow_tmp_conventions(self):
        font = build_font()
        tile = tmp_atlas.render_tiles(font, "a", 40.0, 5)[0]
        self.assertEqual(tile.image.shape, (tile.rect_h + 10, tile.rect_w + 10))
        self.assertGreater(tile.image[5 + tile.rect_h // 2].max(), 128)   # środek laski: wnętrze (> 0,5)
        self.assertLess(tile.image[0, 0], 30)                            # róg marginesu: tło
        m = tile.metrics
        self.assertAlmostEqual(m["m_HorizontalAdvance"] * 64 % 1, 0)      # 26.6 jak FreeType
        hinted = tmp_atlas.render_tiles(font, "a", 40.0, 5, render_mode=4169)[0]
        self.assertEqual(hinted.metrics["m_Width"], float(hinted.rect_w))

    def test_patch_fills_free_space_without_touching_existing_glyphs(self):
        t = self.asset()
        before = self.atlas(t)
        tiles = tmp_atlas.render_tiles(self.polish_font(), "ąę", 40.0, 5)
        after, report = tmp_atlas.patch(t, before, tiles)
        self.assertEqual(sorted(report.added), ["ą", "ę"])
        self.assertIsNone(report.grown_to)
        np.testing.assert_array_equal(after[-22:, :30], before[-22:, :30])
        boxes = t["m_UsedGlyphRects"]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                self.assertFalse(tmp_atlas._intersects(a, b), (a, b))
        self.assertEqual([c["m_Unicode"] for c in t["m_CharacterTable"]],
                         sorted(c["m_Unicode"] for c in t["m_CharacterTable"]))
        # ą dziedziczy kerning po a (jako pierwszy i drugi glif pary)
        self.assertEqual(report.kerning_pairs, 3)

    def test_full_atlas_grows_and_keeps_coordinates(self):
        t = self.asset(w=64, h=64, free=[])
        before = self.atlas(t)
        tiles = tmp_atlas.render_tiles(self.polish_font(), "ą", 40.0, 5)
        after, report = tmp_atlas.patch(t, before, tiles)
        self.assertEqual(report.grown_to, (64, 128))
        self.assertEqual(t["m_AtlasHeight"], 128)
        np.testing.assert_array_equal(after[-64:], np.maximum(before, after[-64:]) * (before > 0)
                                      + after[-64:] * (before == 0))
        rect = t["m_GlyphTable"][-1]["m_GlyphRect"]
        self.assertGreaterEqual(rect["m_Y"], 64)   # nowy glif w dobudowanej górnej części

    def test_letters_composed_in_atlas_keep_the_base_pixel_exact(self):
        """Bez fontu źródłowego: baza z atlasu bez zmian, dorysowany tylko znak."""
        font = build_font()
        t = self.asset(w=512, h=512, free=[{"m_X": 0, "m_Y": 0, "m_Width": 512, "m_Height": 512}])
        t["m_GlyphTable"], t["m_CharacterTable"], t["m_UsedGlyphRects"] = [], [], []
        t["m_FontFeatureTable"] = {"m_GlyphPairAdjustmentRecords": []}
        have = "".join(c for c in "acelnoszHi" if font.getBestCmap().get(ord(c)))
        atlas, _ = tmp_atlas.patch(t, np.zeros((512, 512), dtype=np.uint8),
                                   tmp_atlas.render_tiles(font, have, 40.0, 5))
        tiles, sources = tmp_atlas.tiles_from_atlas(t, atlas, "ąćż")
        self.assertEqual(sorted(tl.char for tl in tiles), ["ą", "ć", "ż"])
        self.assertTrue(all(sources.values()))
        glyphs = {g["m_Index"]: g for g in t["m_GlyphTable"]}
        for tile in tiles:
            base = glyphs[tmp_atlas.characters(t)[ord({"ą": "a", "ć": "c", "ż": "z"}[tile.char])]]
            base_tile = tmp_atlas.glyph_tile(t, atlas, base)
            # nowy kafelek zawiera kafelek bazy (maksimum pól) - nigdzie nie jest od niego "słabszy"
            found = False
            for oy in range(tile.image.shape[0] - base_tile.shape[0] + 1):
                for ox in range(tile.image.shape[1] - base_tile.shape[1] + 1):
                    region = tile.image[oy:oy + base_tile.shape[0], ox:ox + base_tile.shape[1]]
                    if (region >= base_tile).all() and (region == base_tile).mean() > 0.6:
                        found = True
            self.assertTrue(found, tile.char)
            self.assertGreater(tile.image.sum(), base_tile.sum())   # doszedł znak

    def test_existing_letters_are_skipped_and_preview_renders(self):
        t = self.asset()
        tiles = tmp_atlas.render_tiles(self.polish_font(), "aą", 40.0, 5)
        after, report = tmp_atlas.patch(t, self.atlas(t), tiles)
        self.assertEqual(report.added, ["ą"])
        self.assertEqual(report.skipped, [("a", "asset już ma ten znak")])
        image = tmp_atlas.render_text(t, after, "ąa")
        self.assertGreater(int(image.max()), 200)


def _unityfs(blocks: list[bytes], version: int = 6) -> bytes:
    """Syntetyczny bundle UnityFS bez kompresji (do testu CRC)."""
    import struct
    info = b"\0" * 16 + struct.pack(">i", len(blocks))
    info += b"".join(struct.pack(">IIH", len(b), len(b), 0) for b in blocks) + struct.pack(">i", 0)
    head = b"UnityFS\0" + struct.pack(">I", version) + b"5.x.x\0" + b"2021.3.1f1\0"
    body = b"".join(blocks)
    head += struct.pack(">qIII", 0, len(info), len(info), 0)
    if version >= 7:
        head += b"\0" * ((16 - len(head) % 16) % 16)
    return head + info + body


class AddressablesTests(unittest.TestCase):
    def test_bundle_crc_is_crc32_of_uncompressed_blocks(self):
        import zlib

        from fontpl import addressables as ad
        blocks = [b"pierwszy blok", b"drugi" * 100]
        for version in (6, 7):
            self.assertEqual(ad.bundle_crc(_unityfs(blocks, version)), zlib.crc32(b"".join(blocks)))

    def test_catalog_bin_gets_new_crc_and_size(self):
        import struct

        from fontpl import addressables as ad
        old, new = _unityfs([b"stary"]), _unityfs([b"nowy, dluzszy blok"])
        name = "abc123.bundle"
        entry = (b"prefix\\" + name.encode() + b" \0\0\0" + b"0" * 32 + b"\1\0\0\0\2\0\0\0"
                 + struct.pack("<I", ad.bundle_crc(old)) + struct.pack("<I", len(old)) + b"tail")
        out, change = ad.update_catalog("catalog.bin", entry, name, old, new)
        self.assertEqual(len(out), len(entry))
        self.assertEqual(change.new_crc, ad.bundle_crc(new))
        self.assertIn(struct.pack("<II", ad.bundle_crc(new), len(new)), out)

    def test_catalog_bin_rejects_mismatched_crc(self):
        import struct

        from fontpl import addressables as ad
        old, new = _unityfs([b"stary"]), _unityfs([b"nowy"])
        entry = b"x.bundle" + b"\0" * 8 + struct.pack("<II", 12345, len(old))
        with self.assertRaisesRegex(ValueError, "CRC"):
            ad.update_catalog("catalog.bin", entry, "x.bundle", old, new)

    @staticmethod
    def _json_catalog(old: bytes, crc: int):
        import base64
        obj = ('{"m_Hash":"aa","m_Crc":' + str(crc) + ',"m_Timeout":0,"m_BundleName":"b1","m_AssetLoadMode":0,'
               '"m_BundleSize":' + str(len(old)) + ',"m_UseCrcForCachedBundles":false}')
        extra = b"\x07\x05bin" + obj.encode("utf-16-le") + b"\x01"   # nieparzysta długość jak w grze
        return extra, json.dumps({"m_ExtraDataString": base64.b64encode(extra).decode(), "inne": [1]}).encode()

    def _patched(self, old: bytes, new: bytes):
        import base64

        from fontpl import addressables as ad
        extra, catalog = self._json_catalog(old, ad.bundle_crc(old))
        out, change = ad.update_catalog("catalog.json", catalog, "b1.bundle", old, new)
        data = json.loads(out)
        new_extra = base64.b64decode(data["m_ExtraDataString"])
        self.assertEqual(len(new_extra), len(extra))               # przesunięcia w katalogu bez zmian
        self.assertEqual(data["inne"], [1])
        return json.loads(new_extra[5:-1].decode("utf-16-le")), change

    def test_catalog_json_keeps_lengths_and_valid_json(self):
        from fontpl import addressables as ad

        def bundle_with_crc_digits(digits: int, seed: str) -> bytes:
            n = 0
            while len(str(ad.bundle_crc(b := _unityfs([f"{seed}{n}".encode()])))) != digits:
                n += 1
            return b
        old, new = bundle_with_crc_digits(10, "stary"), bundle_with_crc_digits(9, "nowy")
        parsed, change = self._patched(old, new)
        self.assertEqual((parsed["m_Crc"], parsed["m_BundleSize"]), (ad.bundle_crc(new), len(new)))
        self.assertNotIn("UWAGA", change.note)

    def test_catalog_json_rejects_unrepresentable_crc(self):
        from fontpl import addressables as ad
        n = 0
        while len(str(ad.bundle_crc(old := _unityfs([f"s{n}".encode()])))) != 9:
            n += 1
        while len(str(ad.bundle_crc(new := _unityfs([f"n{n}".encode()])))) != 10:
            n += 1
        with self.assertRaisesRegex(ValueError, "CRC"):
            self._patched(old, new)


class UnityGameTests(unittest.TestCase):
    def test_font_bytes_pass_all_options_and_skip_ttc(self):
        from unittest import mock

        from fontpl import unity_game
        seen = []
        with mock.patch("fontpl.fix.fix_face", side_effect=lambda font, opts: seen.append(opts) or
                        type("R", (), {"changed": False, "skipped": []})()):
            raw = io.BytesIO()
            build_font().save(raw)
            unity_game._fix_font_bytes(raw.getvalue(), "ą", None,
                                       font_options=Options(rebuild_ogoneks=True, widen_l=True))
        self.assertTrue(seen[0].rebuild_ogoneks and seen[0].widen_l)
        self.assertEqual(seen[0].chars, "ą")
        collection = TTCollection()
        collection.fonts = [build_font()]
        ttc = io.BytesIO()
        collection.save(ttc)
        data, _font, why = unity_game._fix_font_bytes(ttc.getvalue(), "ą", None)
        self.assertIsNone(data)
        self.assertIn("TTC", why)
        self.assertEqual(unity_game._ogoneks_to_rebuild("ąćĘ", Options(rebuild_ogoneks=True)), "ąĘ")
        self.assertEqual(unity_game._ogoneks_to_rebuild("ąćĘ", Options()), "")

    def test_previews_use_chosen_data_dir_when_game_has_two(self):
        import importlib.util

        from fontpl import unity_game
        if importlib.util.find_spec("UnityPy") is None:
            self.skipTest("UnityPy tylko we wspólnym .venv toolboxa, nie w CI FontPL")
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "Gra"
            for name in ("Gra_Data", "Gra_Linux_Data"):
                (game / name).mkdir(parents=True)
                (game / name / "globalgamemanagers").write_bytes(b"")
            # Dawniej _previews szukał katalogu danych od nowa i padał na dwóch *_Data.
            unity_game._previews(game / "Gra_Data", Path(tmp) / "out", unity_game.FixReport(), "ą")

    def test_catalog_error_is_reported_not_raised(self):
        from unittest import mock

        from fontpl import unity_game
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "Gra" / "Gra_Data"
            aa = data_dir / "StreamingAssets" / "aa"
            aa.mkdir(parents=True)
            (aa / "catalog.json").write_bytes(b'{"x": "fonts.bundle"}')
            old, new = aa / "fonts.bundle", Path(tmp) / "fonts.bundle"
            old.write_bytes(b"old")
            new.write_bytes(b"new")
            report = unity_game.FixReport()
            with mock.patch("fontpl.addressables.update_catalog", side_effect=ValueError("dwa wpisy")):
                unity_game._update_catalogs(data_dir, data_dir.parent, Path(tmp) / "out", [(old, new)], report)
            self.assertTrue(any("dwa wpisy" in p and "nie wgrywaj fonts.bundle" in p for p in report.errors))
            self.assertEqual(report.files, [])

    def test_fonts_of_other_scripts_are_skipped_by_default(self):
        from fontpl.unity_game import _wanted
        for name in ("NotoSansJP-Bold SDF", "Noto Sans SC", "NotoSansThai-Regular SDF", "NotoSansKR SDF"):
            self.assertFalse(_wanted(name, (), ()), name)
            self.assertTrue(_wanted(name, ("NotoSansJP", "Noto Sans SC", "Thai", "KR"), ()), name)
        for name in ("LTMuseum-Bold SDF", "SofiaSansSemiCondensed-Bold SDF", "DOMINICA", "LiberationSans SDF"):
            self.assertTrue(_wanted(name, (), ()), name)
        self.assertFalse(_wanted("LiberationSans SDF", (), ("Liberation",)))


class StrokeLengthTests(unittest.TestCase):
    def test_lslash_protrusion_does_not_grow_with_stem(self):
        """W 98 krojach długość kreski ł nie zależy od grubości laski - w krojach grubych
        model proporcjonalny dawał kreskę o 59% za długą (za szerokie ł)."""
        reach = []
        for stem in (60, 180):   # laska cienka i bardzo gruba
            font = build_font(override={"l": _rects((200, 0, 200 + stem, 760))})
            profile = FontProfile(font)
            left, right, _ = synth.stem_span(profile, "l")
            box = g.bounds(synth.stroke(profile, "l"))
            reach.append(((left - box.x0) / UPM, (box.x1 - right) / UPM))
        self.assertAlmostEqual(reach[0][0], reach[1][0], delta=0.002)
        self.assertAlmostEqual(reach[0][1], reach[1][1], delta=0.002)
        self.assertAlmostEqual(reach[0][0], synth.STROKE_SANS.left, delta=0.002)


class AcuteAndPixelRegressionTests(unittest.TestCase):
    """Regresje kresek (przecinek, CJK, kursywa, lewitacja), pikseli, ostrzeżeń i kern."""

    def test_comma_like_grave_is_rejected_and_falls_back_to_drawn(self):
        comma_grave = [[(140, 560), (165, 560), (125, 640), (145, 700), (95, 700), (95, 635)]]
        font = build_font(override={"grave": comma_grave})
        result = fix_face(font, Options(chars="ś", twin_dirs=None))
        self.assertEqual(methods(result), {"ś": "rysowany"})

    def test_oversized_cjk_acute_is_rejected(self):
        cjk_acute = [[(100, 550), (180, 550), (460, 900), (380, 900)]]  # 0.35 x 0.36 em
        font = build_font(grave=False, extra={"uni0301": ("\u0301", cjk_acute)})
        result = fix_face(font, Options(chars="ś", twin_dirs=None))
        self.assertEqual(methods(result), {"ś": "rysowany"})

    def test_italic_mirrored_grave_follows_italic_slant(self):
        slant = 0.2
        font = build_font(slant=slant, grave=True)
        result = fix_face(font, Options(chars="ś", twin_dirs=None))
        self.assertEqual(sources(result), {"ś": "kreska lustro U+0060"})
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        mark = g.difference(g.glyph_path(glyphs, cmap[ord("ś")]), g.glyph_path(glyphs, cmap[ord("s")]))
        ub = g.bounds(g.sheared(mark, -slant, g.bounds(mark).cy))
        upright = g.sheared(mark, -slant, g.bounds(mark).cy)
        bot = g.band_box(upright, ub.y0 - 1, ub.y0 + ub.height * 0.35)
        top = g.band_box(upright, ub.y0 + ub.height * 0.65, ub.y1 + 1)
        self.assertGreater((top.cx - bot.cx) / ub.height, 0.25)

    def test_floating_standalone_acute_does_not_float_above_x_height(self):
        high_acute = [[(200, 760), (270, 760), (350, 900), (280, 900)]]
        font = build_font(grave=False, extra={"uni0301": ("\u0301", high_acute)})
        fix_face(font, Options(chars="śŚ", twin_dirs=None))
        font = roundtrip(font)
        self.assertLess(mark_of(font, "ś", "s").y0, 600)
        self.assertLess(mark_of(font, "Ś", "S").y0, 790)

    def test_uppercase_acute_donor_for_lowercase_keeps_safe_gap(self):
        upper_acute = [[(240, 740), (310, 740), (400, 880), (330, 880)]]  # 40 nad E (700)
        tall_s = _rects((60, 0, 440, 90), (350, 0, 440, 260), (60, 215, 440, 305),
                        (60, 260, 150, 520), (60, 430, 440, 520))
        font = build_font(grave=False, override={"s": tall_s},
                          extra={"Eacute": ("É", SHAPES["E"] + upper_acute)})
        result = fix_face(font, Options(chars="ś", twin_dirs=None))
        self.assertEqual(sources(result), {"ś": "kreska z É"})
        self.assertGreaterEqual(mark_of(roundtrip(font), "ś", "s").y0, 520 + 40 - 2)

    def test_options_and_cli_flags_force_drawn_accents_or_skip_mirror_grave(self):
        font = build_font(extra={"eacute": ("é", SHAPES["e"] + ACUTE_WEDGE)})
        res_no_grave = fix_face(build_font(grave=True), Options(chars="ś", twin_dirs=None, mirror_grave=False))
        self.assertEqual(methods(res_no_grave), {"ś": "rysowany"})
        res_drawn = fix_face(font, Options(chars="ś", twin_dirs=None, drawn_accents=True))
        self.assertEqual(methods(res_drawn), {"ś": "rysowany"})
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "t.ttf"
            out_dir = Path(tmp) / "out"
            build_font(extra={"eacute": ("é", SHAPES["e"] + ACUTE_WEDGE)}).save(str(src))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli_main(["napraw", str(src), "-o", str(out_dir), "--bez-blizniaka",
                                 "--rysowane-akcenty", "--bez-lustra-grawisu"])
            self.assertEqual(code, 0, buf.getvalue())
            self.assertIn("kreska rysowana", buf.getvalue())

    def test_pixel_font_subpixel_dot_does_not_vanish(self):
        # Kropka 1x1 (50x50) w i oraz litera z/Z o nieparzystej liczbie pikseli szerokości
        pixel_i = _rects((50, 0, 100, 500), (50, 600, 100, 650))
        pixel_z = _rects((50, 0, 400, 50), (50, 450, 400, 500), (200, 50, 250, 450))
        pixel_Z = _rects((50, 0, 400, 50), (50, 650, 400, 700), (200, 50, 250, 650))
        font = build_font(grid=50, grave=False, override={"i": pixel_i, "z": pixel_z, "Z": pixel_Z})
        fix_face(font, Options(chars="żŻ", twin_dirs=None))
        font = roundtrip(font)
        self.assertIsNotNone(mark_of(font, "ż", "z"))
        self.assertIsNotNone(mark_of(font, "Ż", "Z"))

    def test_legacy_kern_table_splits_when_exceeding_limit(self):
        from unittest import mock

        from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0

        from fontpl import writer as w

        font = build_font(kerning=False)
        kern = newTable("kern")
        kern.version = 0
        sub = KernTable_format_0()
        sub.version, sub.coverage, sub.kernTable = 0, 1, {("T", "a"): -70, ("a", "v"): -30, ("c", "o"): -20}
        kern.kernTables = [sub]
        font["kern"] = kern
        font = roundtrip(font)
        with mock.patch.object(w, "_KERN_MAX_PAIRS", 4):
            fix_face(font, Options(chars="ąęó", twin_dirs=None))
        font = roundtrip(font)
        self.assertGreater(len(font["kern"].kernTables), 1)
        all_pairs = {}
        for tbl in font["kern"].kernTables:
            all_pairs.update(tbl.kernTable)
        cmap = font.getBestCmap()
        self.assertEqual(all_pairs[("T", cmap[ord("ą")])], -70)
        self.assertEqual(all_pairs[("c", cmap[ord("ó")])], -20)

    def test_quality_warnings_for_ebdt_ascender_and_mirror_grave(self):
        tall_s = _rects((50, 0, 440, 90), (50, 560, 440, 650), (50, 90, 150, 560))
        font = build_font(override={"s": tall_s})
        font["hhea"].ascent = 750
        font["OS/2"].usWinAscent = 750
        font["EBDT"] = newTable("EBDT")
        font["EBDT"].version = 2.0
        font["EBDT"].strikeData = []
        result = fix_face(font, Options(chars="ś", twin_dirs=None))
        joined = "\n".join(result.warnings)
        self.assertIn("EBDT", joined)
        self.assertIn("powyżej ascendera", joined)
        self.assertIn("U+0060", joined)


class P2RegressionTests(unittest.TestCase):
    """P2: pochylenie, all_caps, okruchy dawców, ł, fonty zmienne, bitmapy, stary TMP, podgląd."""

    def test_slant_conflict_without_l_is_upright(self):
        # brak l, I w lewo, H w prawo, italicAngle 0 (jak 7600-ORIGINAL)
        lean_i = [[(60, 0), (150, 0), (150 - 210, 700), (60 - 210, 700)]]
        lean_h = [[(x0 + 0, 0), (x1, 0), (x1 + 210, 700), (x0 + 210, 700)] for x0, x1 in ((60, 150), (430, 520))]
        font = build_font(extra={"I": ("I", lean_i)}, override={"H": lean_h})
        del font["glyf"].glyphs["l"]  # usunięcie z cmap wystarczy
        for table in font["cmap"].tables:
            table.cmap.pop(ord("l"), None)
        self.assertEqual(FontProfile(font).slant, 0.0)

    def test_slant_keeps_l_when_header_says_italic(self):
        font = build_font(slant=0.2)
        font["post"].italicAngle = -11.3
        self.assertAlmostEqual(FontProfile(font).slant, 0.2, delta=0.02)

    def test_all_caps_detected_and_lowercase_acute_uses_uppercase_rules(self):
        caps = {c: SHAPES[c.upper()] for c in "acenosz"} | {"l": SHAPES["L"], "i": SHAPES["H"]}
        font = build_font(override=caps)
        profile = FontProfile(font)
        self.assertTrue(profile.all_caps)
        self.assertFalse(FontProfile(build_font()).all_caps)
        fix_face(font, Options(chars="śŚ", twin_dirs=None))
        font = roundtrip(font)
        lo, up = mark_of(font, "ś", "s"), mark_of(font, "Ś", "S")
        self.assertAlmostEqual(lo.y0, up.y0, delta=2)

    def test_above_drops_micro_seams(self):
        from fontpl import donors
        acute = g.polygon([(250, 560), (330, 560), (420, 700), (340, 700)])
        seam = g.rect(100, 520, 104, 524)
        res = donors._above(_join(acute, seam), g.Box(60, 0, 460, 500))
        self.assertEqual(len(g.contours(res)), 1)

    def test_widen_l_grows_advance_and_keeps_ink_inside(self):
        narrow = build_font(advances={"l": 210})
        wide = build_font(advances={"l": 210})
        fix_face(narrow, Options(chars="ł", twin_dirs=None))
        fix_face(wide, Options(chars="ł", twin_dirs=None, widen_l=True))
        narrow, wide = roundtrip(narrow), roundtrip(wide)
        n_adv = narrow["hmtx"][narrow.getBestCmap()[ord("ł")]][0]
        w_name = wide.getBestCmap()[ord("ł")]
        self.assertGreater(wide["hmtx"][w_name][0], n_adv)
        self.assertGreaterEqual(g.bounds(g.glyph_path(wide.getGlyphSet(), w_name)).x0, -1)

    def test_parse_instance(self):
        from fontpl.fix import parse_instance
        self.assertIsNone(parse_instance(None))
        self.assertEqual(parse_instance(""), {})
        self.assertEqual(parse_instance("Default"), {})
        self.assertEqual(parse_instance("wght=700, wdth=100"), {"wght": 700.0, "wdth": 100.0})
        for bad in ("wght", "=7", "wght=x"):
            with self.assertRaises(ValueError):
                parse_instance(bad)

    @staticmethod
    def variable_font() -> TTFont:
        from fontTools.ttLib.tables.TupleVariation import TupleVariation
        font = build_font()
        fb = FontBuilder(font=font)
        fb.setupFvar([("wght", 100, 400, 900, "Weight")], [])
        fb.setupGvar({name: [TupleVariation({"wght": (0, 1, 1)}, [(0, 0)] * (len(font["glyf"][name].coordinates)
                                                                       if font["glyf"][name].numberOfContours > 0
                                                                       else 0) + [(0, 0)] * 4)]
                      for name in font.getGlyphOrder()})
        return roundtrip(font)

    def test_instance_takes_weight_name_from_stat(self):
        font = self.variable_font()
        FontBuilder(font=font).setupStat([{"tag": "wght", "name": "Weight", "values": [
            {"value": 400, "name": "Regular", "flags": 0x2}, {"value": 700, "name": "Bold"}]}])
        fix_face(font, Options(chars="ą", twin_dirs=None, instance={"wght": 700}))
        self.assertIn("Bold", font["name"].getDebugName(2))

    def test_variable_font_needs_instance_and_instance_fixes_it(self):
        with self.assertRaises(FontWriteError) as ctx:
            fix_face(self.variable_font(), Options(chars="ą", twin_dirs=None))
        self.assertIn("--instancja", str(ctx.exception))
        font = self.variable_font()
        result = fix_face(font, Options(chars="ą", twin_dirs=None, instance={}))
        self.assertNotIn("fvar", font)
        self.assertEqual([b.letter.char for b in result.built], ["ą"])
        with self.assertRaises(ValueError):
            fix_face(self.variable_font(), Options(chars="ą", twin_dirs=None, instance={"wdth": 90}))

    def test_drop_bitmaps_removes_tables_and_warning(self):
        font = build_font()
        font["EBDT"] = newTable("EBDT")
        font["EBDT"].version, font["EBDT"].strikeData = 2.0, []
        result = fix_face(font, Options(chars="ą", twin_dirs=None, drop_bitmaps=True))
        self.assertNotIn("EBDT", font)
        self.assertFalse(any("EBDT" in w for w in result.warnings))

    def test_preview_highlights_added_marks(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "a.ttf", Path(tmp) / "b.ttf"
            build_font().save(str(src))
            fix_file(src, dst, Options(twin_dirs=None))
            png = render.preview(dst, Path(tmp) / "p.png", before=src)
            arr = np.asarray(Image.open(png).convert("RGB"))
            self.assertGreater(int(np.all(arr == (215, 45, 45), axis=-1).sum()), 100)

    @staticmethod
    def new_asset(point_size=40.0, chars="acelnoszHi"):
        font = build_font()
        t = TmpAtlasTests.asset(None, w=512, h=512, free=[{"m_X": 0, "m_Y": 0, "m_Width": 512, "m_Height": 512}])
        t["m_GlyphTable"], t["m_CharacterTable"], t["m_UsedGlyphRects"] = [], [], []
        t["m_FaceInfo"]["m_PointSize"] = point_size
        t["m_FontFeatureTable"] = {"m_GlyphPairAdjustmentRecords": []}
        have = "".join(c for c in chars if font.getBestCmap().get(ord(c)))
        atlas, _ = tmp_atlas.patch(t, np.zeros((512, 512), dtype=np.uint8),
                                   tmp_atlas.render_tiles(font, have, point_size, 5))
        return t, atlas

    def test_old_tmp_format_reads_patches_grows_and_renders(self):
        t_new, atlas = self.new_asset()
        h = atlas.shape[0]
        old = {"m_Name": "Old SDF",
               "m_fontInfo": {"AtlasWidth": 512, "AtlasHeight": h, "PointSize": 40.0, "Padding": 5,
                              "Ascender": 36.0, "Descender": -12.0},
               "fontCreationSettings": {"renderMode": 4165},
               "m_kerningInfo": {"kerningPairs": [{"AscII_Left": ord("a"), "AscII_Right": ord("a"),
                                                   "XadvanceOffset": -2.0}]},
               "m_glyphInfoList": []}
        glyphs = {gl["m_Index"]: gl for gl in t_new["m_GlyphTable"]}
        for c in t_new["m_CharacterTable"]:
            gl = glyphs[c["m_GlyphIndex"]]
            r, m = gl["m_GlyphRect"], gl["m_Metrics"]
            old["m_glyphInfoList"].append({"id": c["m_Unicode"], "x": float(r["m_X"]),
                                           "y": float(h - (r["m_Y"] + r["m_Height"])),
                                           "width": float(r["m_Width"]), "height": float(r["m_Height"]),
                                           "xOffset": m["m_HorizontalBearingX"], "yOffset": m["m_HorizontalBearingY"],
                                           "xAdvance": m["m_HorizontalAdvance"], "scale": 1.0})
        self.assertTrue(tmp_atlas.tmp_format.is_old_format(old))
        self.assertIn(ord("a"), tmp_atlas.characters(old))
        a_before = tmp_atlas.glyph_tile(old, atlas, next(x for x in old["m_glyphInfoList"] if x["id"] == ord("a")))
        tiles, _ = tmp_atlas.tiles_from_atlas(old, atlas, "ąć")
        self.assertEqual(sorted(tl.char for tl in tiles), ["ą", "ć"])
        new_atlas, report = tmp_atlas.patch(old, atlas, tiles)
        self.assertEqual(sorted(report.added), ["ą", "ć"])
        self.assertGreaterEqual(report.kerning_pairs, 1)
        self.assertIn(ord("ą"), tmp_atlas.characters(old))
        a_after = tmp_atlas.glyph_tile(old, new_atlas, next(x for x in old["m_glyphInfoList"] if x["id"] == ord("a")))
        np.testing.assert_array_equal(a_before, a_after)
        self.assertGreater(int(tmp_atlas.render_text(old, new_atlas, "ąća").max()), 200)
        # pełny atlas: podwojenie wysokości przesuwa y starych wpisów (y liczone od góry)
        y_a = next(x for x in old["m_glyphInfoList"] if x["id"] == ord("a"))["y"]
        grown, rep = tmp_atlas.patch(old, new_atlas, tmp_atlas.tiles_from_atlas(old, new_atlas, "ę")[0],
                                     allow_grow=True)
        if rep.grown_to:
            self.assertEqual(old["m_fontInfo"]["AtlasHeight"], grown.shape[0])
            self.assertEqual(next(x for x in old["m_glyphInfoList"] if x["id"] == ord("a"))["y"], y_a + h)
        grow_atlas = np.zeros((64, 512), dtype=np.uint8)
        tiny = {"m_fontInfo": {"AtlasWidth": 512, "AtlasHeight": 64, "Padding": 5, "PointSize": 40.0},
                "m_glyphInfoList": [{"id": 1, "x": 0.0, "y": 0.0, "width": 512.0, "height": 54.0,
                                     "xOffset": 0, "yOffset": 0, "xAdvance": 1, "scale": 1.0}]}
        grow_atlas[:59] = 1
        _, rep2 = tmp_atlas.patch(tiny, grow_atlas, tiles[:1])
        self.assertEqual(rep2.grown_to, (512, 128))
        self.assertEqual(tiny["m_glyphInfoList"][0]["y"], 64.0)

    def test_adaptive_scale_and_direct_mark_keep_base(self):
        t, atlas = self.new_asset(point_size=40.0, chars="acelnoszHi")
        tiles, sources = tmp_atlas.tiles_from_atlas(t, atlas, "ż")
        self.assertEqual([tl.char for tl in tiles], ["ż"])
        self.assertTrue(sources["ż"].startswith("font:"))
        glyphs = {gl["m_Index"]: gl for gl in t["m_GlyphTable"]}
        base = tmp_atlas.glyph_tile(t, atlas, glyphs[tmp_atlas.characters(t)[ord("z")]])
        self.assertGreater(int(tiles[0].image.sum()), int(base.sum()))

    def test_fix_dynamic_asset_inlines_texture(self):
        from types import SimpleNamespace
        from unittest import mock

        from fontpl import unity_game
        stream = SimpleNamespace(path="sharedassets0.resS", offset=10, size=20)
        tex = SimpleNamespace(m_IsReadable=False, m_StreamData=stream, image=Image.new("RGBA", (4, 4)),
                              m_TextureFormat=1, set_image=mock.Mock(), save=mock.Mock())
        tex_obj = SimpleNamespace(read=lambda: tex)
        obj = SimpleNamespace(assets_file=SimpleNamespace(objects={7: tex_obj}), save_typetree=mock.Mock())
        asset = SimpleNamespace(obj=obj, nodes=None)
        t = {"m_AtlasPopulationMode": 1, "m_IsMultiAtlasTexturesEnabled": 0,
             "m_AtlasTextures": [{"m_FileID": 0, "m_PathID": 7}]}
        fixed = unity_game._fix_dynamic_asset(asset, t)
        self.assertEqual(t["m_IsMultiAtlasTexturesEnabled"], 1)
        self.assertTrue(tex.m_IsReadable)
        self.assertEqual((stream.path, stream.offset, stream.size), ("", 0, 0))
        tex.save.assert_called_once()
        obj.save_typetree.assert_called_once_with(t)
        self.assertEqual(set(fixed), {"MultiAtlas=1", "m_IsReadable=True", ".resS inline"})

    def test_slant_rejects_curved_l_outlier_but_keeps_decorative_italic(self):
        # zakrzywione l (~0.45), ale I/H/F/E spójnie ~0.26 (jak 7684-ORIGINAL) -> 0.26
        curved_l = [[(60, 0), (150, 0), (150 + 315, 700), (60 + 315, 700)]]
        font = build_font(slant=0.26, override={"l": curved_l},
                          extra={"I": ("I", SHAPES["H"][:1]), "F": ("F", SHAPES["E"])})
        self.assertAlmostEqual(FontProfile(font).slant, 0.26, delta=0.02)
        # kursywa Z003: rozbieżne I/H/F/E -> bierzemy l (z italicAngle != 0)
        z003 = build_font(slant=0.24, extra={"I": ("I", [[(60, 0), (150, 0), (150 - 170, 700), (60 - 170, 700)]])})
        z003["post"].italicAngle = -14.0
        self.assertAlmostEqual(FontProfile(z003).slant, 0.24, delta=0.02)

    def test_uppercase_acutes_align_to_cap_height_despite_overshoot(self):
        overshoot_c = _rects((60, -20, 150, 725), (60, -20, 500, 70), (60, 635, 500, 725))
        font = build_font(grave=False, override={"C": overshoot_c},
                          extra={"uni0301": ("\u0301", ACUTE_WEDGE)})
        fix_face(font, Options(chars="ĆŃ", twin_dirs=None))
        font = roundtrip(font)
        c_mark = mark_of(font, "Ć", "C")
        n_mark = mark_of(font, "Ń", "N")
        self.assertAlmostEqual(c_mark.y0, n_mark.y0, delta=2)

    def test_overwrite_unused_reclaims_slots_at_max_glyphs(self):
        from unittest import mock

        from fontpl import writer as w
        for cff in (False, True):
            extra = {"u_unmapped": ("\uE001", SHAPES["v"]), "pua_slot": ("\uE123", SHAPES["v"])}
            font = build_font(cff=cff, extra=extra)
            for t in font["cmap"].tables:
                if t.isUnicode():
                    t.cmap.pop(0xE001, None)
            count = len(font.getGlyphOrder())
            with mock.patch.object(w, "MAX_GLYPHS", count):
                with self.assertRaises(FontWriteError) as ctx:
                    fix_face(roundtrip(font), Options(chars="ąę", twin_dirs=None))
                self.assertIn("--nadpisz-nieuzywane", str(ctx.exception))
                res = fix_face(font, Options(chars="ąę", twin_dirs=None, overwrite_unused=True))
                self.assertEqual(len(res.built), 2)
                self.assertEqual(len(font.getGlyphOrder()), count)
                saved = roundtrip(font)
                self.assertTrue(all(s.ok for s in report(saved, "ąę")))

    def test_lower_from_upper_maps_lowercase_polish_when_base_missing(self):
        font = build_font()
        for ch in "acelnosz":
            for t in font["cmap"].tables:
                t.cmap.pop(ord(ch), None)
        res = fix_face(font, Options(twin_dirs=None, lower_from_upper=True))
        self.assertEqual(res.skipped, [])
        self.assertEqual(len(res.built), 18)
        saved = roundtrip(font)
        cmap = saved.getBestCmap()
        for ch in "ąćęłńóśźż":
            self.assertEqual(cmap[ord(ch)], cmap[ord(ch.upper())])

    def test_multi_atlas_tmp_tiles_patch_and_render(self):
        t, p0 = P2RegressionTests.new_asset(point_size=40.0, chars="acelnoszHi")
        p1 = np.zeros_like(p0)
        t["m_AtlasTextures"] = [{"m_FileID": 0, "m_PathID": 10}, {"m_FileID": 0, "m_PathID": 11}]
        tiles, _ = tmp_atlas.tiles_from_atlas(t, [p0, p1], "ą")
        after_p1, rep = tmp_atlas.patch(t, p1, tiles, atlas_index=1)
        self.assertEqual(rep.added, ["ą"])
        gid = tmp_atlas.characters(t)[ord("ą")]
        glyph = next(gl for gl in t["m_GlyphTable"] if gl["m_Index"] == gid)
        self.assertEqual(glyph["m_AtlasIndex"], 1)
        self.assertGreater(int(tmp_atlas.render_text(t, [p0, after_p1], "aą").max()), 200)

    def test_unity_tmp_resolves_external_file_id(self):
        from types import SimpleNamespace

        from fontpl import unity_tmp
        tex_obj = SimpleNamespace(path_id=99, tag="external-tex")
        ext_file = SimpleNamespace(name="CAB-sharedassets1.assets", objects={99: tex_obj}, files={})
        main_file = SimpleNamespace(
            externals=[SimpleNamespace(path="archive:/CAB-sharedassets1.assets/sharedassets1.assets",
                                       name="sharedassets1.assets")],
            environment=SimpleNamespace(files={"sharedassets1.assets": ext_file}),
            objects={},
        )
        main_file.externals[0].name = "sharedassets1.assets"
        ext_file.name = "sharedassets1.assets"
        obj = SimpleNamespace(assets_file=main_file)
        resolved = unity_tmp._resolve(obj, {"m_FileID": 1, "m_PathID": 99})
        self.assertIs(resolved, tex_obj)

    def test_catalog_json_shifts_entry_data_offsets_when_entry_grows(self):
        import base64
        import struct

        from fontpl import addressables as ad
        old, new = _unityfs([b"a" * 50]), _unityfs([b"b" * 2000])
        crc_old = ad.bundle_crc(old)
        obj1 = ('{"m_Hash":"aa","m_Crc":' + str(crc_old) + ',"m_Timeout":0,"m_BundleName":"b1","m_AssetLoadMode":0,'
                '"m_BundleSize":' + str(len(old)) + ',"m_UseCrcForCachedBundles":false}')
        b1 = obj1.encode("utf-16-le")
        b2 = '{"m_Hash":"bb"}'.encode("utf-16-le")
        extra = (b"\x07" + struct.pack("<I", len(b1)) + b1
                 + b"\x07" + struct.pack("<I", len(b2)) + b2)
        off1 = 0
        off2 = 5 + len(b1)
        entry_data = bytearray(struct.pack("<i", 2))
        entry_data += b"\x00" * 16 + struct.pack("<i", off1) + b"\x00" * 8
        entry_data += b"\x00" * 16 + struct.pack("<i", off2) + b"\x00" * 8
        catalog = json.dumps({
            "m_ExtraDataString": base64.b64encode(extra).decode(),
            "m_EntryDataString": base64.b64encode(bytes(entry_data)).decode(),
        }).encode()
        out, change = ad.update_catalog("catalog.json", catalog, "b1.bundle", old, new)
        self.assertEqual(change.new_crc, ad.bundle_crc(new))
        self.assertNotIn("UWAGA", change.note)
        data = json.loads(out)
        new_extra = base64.b64decode(data["m_ExtraDataString"])
        new_len = struct.unpack_from("<I", new_extra, 1)[0]
        parsed1 = json.loads(new_extra[5:5 + new_len].decode("utf-16-le"))
        self.assertEqual((parsed1["m_Crc"], parsed1["m_BundleSize"]), (ad.bundle_crc(new), len(new)))
        new_ed = base64.b64decode(data["m_EntryDataString"])
        self.assertEqual(struct.unpack_from("<i", new_ed, 4 + 16)[0], off1)
        new_off2 = struct.unpack_from("<i", new_ed, 4 + 28 + 16)[0]
        self.assertEqual(new_extra[new_off2 + 5:new_off2 + 5 + len(b2)].decode("utf-16-le"), '{"m_Hash":"bb"}')

    def test_unity_game_fix_font_bytes_handles_fvar_with_instance(self):
        from fontpl import unity_game
        buf = io.BytesIO()
        P2RegressionTests.variable_font().save(buf)
        raw = buf.getvalue()
        data_skip, _, reason = unity_game._fix_font_bytes(raw, "ą", None)
        self.assertIsNone(data_skip)
        self.assertIn("--instancja", reason)
        data_ok, out_ttf, _ = unity_game._fix_font_bytes(raw, "ą", None, font_options=Options(instance={}))
        self.assertIsNotNone(data_ok)
        self.assertNotIn("fvar", out_ttf)
        self.assertTrue(all(s.ok for s in report(out_ttf, "ą")))

    def test_glyph_tile_and_render_text_handle_atlas_edge_clipping(self):
        t = TmpAtlasTests.asset(None, w=64, h=64, pad=5)
        atlas = np.zeros((64, 64), dtype=np.uint8)
        # Glif o lewej krawędzi m_X = 2 < pad (5) i górnej blisko brzegu tekstury
        atlas[64 - 20:, :12] = 255
        edge_gl = {
            "m_Index": 1,
            "m_Metrics": {"m_Width": 10.0, "m_Height": 20.0,
                          "m_HorizontalBearingX": 0.0, "m_HorizontalBearingY": 18.0,
                          "m_HorizontalAdvance": 14.0},
            "m_GlyphRect": {"m_X": 2, "m_Y": 0, "m_Width": 10, "m_Height": 20},
            "m_Scale": 1.0, "m_AtlasIndex": 0,
        }
        t["m_GlyphTable"] = [edge_gl]
        tile = tmp_atlas.glyph_tile(t, atlas, edge_gl)
        self.assertEqual(tile.shape, (30, 20))
        # lewy margines (kolumny < 0 w atlasie) wyzerowany, brak przesunięcia
        self.assertEqual(int(tile[:, :3].max()), 0)
        self.assertEqual(int(tile[5:25, 3:15].min()), 255)
        img = tmp_atlas.render_text(t, atlas, "a")
        self.assertGreater(int(img.max()), 200)

    def test_multi_atlas_overflow_raises_without_mutating_page_zero(self):
        t, p0 = P2RegressionTests.new_asset(point_size=40.0, chars="acelnoszHi")
        h0 = t["m_AtlasHeight"]
        free0 = list(t["m_FreeGlyphRects"])
        full_p1 = np.full((64, 64), 255, dtype=np.uint8)
        t["m_AtlasTextures"] = [{"m_FileID": 0, "m_PathID": 10}, {"m_FileID": 0, "m_PathID": 11}]
        tiles, _ = tmp_atlas.tiles_from_atlas(t, [p0, full_p1], "ą")
        with self.assertRaisesRegex(ValueError, "brak miejsca"):
            tmp_atlas.patch(t, full_p1, tiles, atlas_index=1)
        self.assertEqual(t["m_AtlasHeight"], h0)
        self.assertEqual(t["m_FreeGlyphRects"], free0)

    def test_overwrite_unused_purges_stale_gdef_gpos_and_kern(self):
        from unittest import mock

        from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0

        from fontpl import writer as w

        font = build_font(kerning=False, extra={"slot": ("\uE001", SHAPES["v"])},
                          fea="feature kern { pos slot T -90; pos T slot -40; } kern;")
        kern = newTable("kern")
        kern.version = 0
        sub = KernTable_format_0()
        sub.version, sub.coverage = 0, 1
        sub.kernTable = {("slot", "T"): -90, ("a", "v"): -30}
        kern.kernTables = [sub]
        font["kern"] = kern
        font = roundtrip(font)
        count = len(font.getGlyphOrder())
        with mock.patch.object(w, "MAX_GLYPHS", count):
            fix_face(font, Options(chars="ą", twin_dirs=None, overwrite_unused=True))
        saved = roundtrip(font)
        self.assertIsNone(pair_value(saved, "slot", "T"))
        self.assertIsNone(pair_value(saved, "T", "slot"))
        self.assertNotIn(("slot", "T"), saved["kern"].kernTables[0].kernTable)
        self.assertIn(("slot", "v"), saved["kern"].kernTables[0].kernTable)

    def test_instance_and_drop_bitmaps_run_even_when_all_chars_present(self):
        from fontTools.ttLib.tables.TupleVariation import TupleVariation
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "complete_var.ttf"
            complete = build_font()
            fix_face(complete, Options(twin_dirs=None))
            fb = FontBuilder(font=complete)
            fb.setupFvar([("wght", 100, 400, 900, "Weight")], [])
            fb.setupGvar({
                name: [TupleVariation({"wght": (0, 1, 1)}, [(0, 0)] * (
                    (len(complete["glyf"][name].coordinates) if complete["glyf"][name].numberOfContours > 0 else 0)
                    + 4
                ))]
                for name in complete.getGlyphOrder()
            })
            complete = roundtrip(fb.font)
            complete["sbix"] = newTable("sbix")
            complete["sbix"].version, complete["sbix"].flags, complete["sbix"].strikes = 1, 1, {}
            complete.save(str(p))
            out_dir = Path(tmp) / "out"
            results = fix_file(p, out_dir / "complete_var.ttf", Options(twin_dirs=None, instance={}, drop_bitmaps=True))
            self.assertTrue(results[0].changed)
            self.assertEqual(results[0].built, [])
            with TTFont(str(out_dir / "complete_var.ttf")) as reopened:
                self.assertNotIn("fvar", reopened)
                self.assertNotIn("sbix", reopened)
                buf = io.BytesIO()
                reopened.save(buf)

    def test_cli_invalid_instance_returns_1_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "t.ttf"
            build_font().save(str(src))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli_main(["napraw", str(src), "-o", str(Path(tmp) / "out"), "--instancja", "badspec"])
            self.assertEqual(code, 1)
            self.assertIn("BŁĄD", buf.getvalue())
            buf2 = io.StringIO()
            with contextlib.redirect_stdout(buf2):
                code2 = cli_main(["unity-napraw", tmp, "-o", str(Path(tmp) / "uout"), "--instancja", "badspec"])
            self.assertEqual(code2, 1)
            self.assertIn("BŁĄD", buf2.getvalue())

    def test_fix_dynamic_asset_resolves_external_texture_and_tracks_touched(self):
        from types import SimpleNamespace
        from unittest import mock

        from fontpl import unity_game
        stream = SimpleNamespace(path="sharedassets1.resS", offset=10, size=20)
        tex = SimpleNamespace(m_IsReadable=False, m_StreamData=stream, image=Image.new("RGBA", (4, 4)),
                              m_TextureFormat=1, set_image=mock.Mock(), save=mock.Mock())
        tex_obj = SimpleNamespace(path_id=88, read=lambda: tex)
        ext_file = SimpleNamespace(name="sharedassets1.assets", objects={88: tex_obj}, files={})
        main_file = SimpleNamespace(
            externals=[SimpleNamespace(path="sharedassets1.assets", name="sharedassets1.assets")],
            environment=SimpleNamespace(files={"sharedassets1.assets": ext_file}),
            objects={},
        )
        obj = SimpleNamespace(assets_file=main_file, save_typetree=mock.Mock())
        asset = SimpleNamespace(obj=obj, nodes=None)
        t = {"m_AtlasPopulationMode": 1, "m_IsMultiAtlasTexturesEnabled": 1,
             "m_AtlasTextures": [{"m_FileID": 1, "m_PathID": 88}]}
        touched = []
        fixed = unity_game._fix_dynamic_asset(asset, t, touched=touched)
        self.assertEqual(set(fixed), {"m_IsReadable=True", ".resS inline"})
        self.assertEqual(touched, [tex_obj, obj])

    def test_unity_tmp_verify_handles_old_format_multiatlas_and_mismatch(self):
        from types import SimpleNamespace
        from unittest import mock

        from fontpl import unity_tmp

        def mk_tex(pid, w, h):
            img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
            return SimpleNamespace(path_id=pid, read=lambda: SimpleNamespace(image=img))

        def mk_asset(name, tree, externals=()):
            assets_file = SimpleNamespace(objects={}, externals=list(externals), environment=None)
            obj = SimpleNamespace(
                type=SimpleNamespace(name="MonoBehaviour"),
                path_id=1,
                assets_file=assets_file,
                serialized_type=SimpleNamespace(nodes=None),
                read_typetree=lambda *_: tree,
            )
            return obj, assets_file

        tex1 = mk_tex(10, 32, 16)
        tex2 = mk_tex(11, 32, 16)
        old_tree = {
            "m_Name": "OldTMP",
            "m_glyphInfoList": [{"id": ord("a"), "x": 1, "y": 1, "width": 4, "height": 4,
                                 "xOffset": 0, "yOffset": 4, "xAdvance": 5}],
            "m_fontInfo": {"AtlasWidth": 32, "AtlasHeight": 16},
            "atlas": {"m_FileID": 0, "m_PathID": 10},
        }
        multi_tree = {
            "m_Name": "MultiTMP", "m_FaceInfo": {"m_PointSize": 32},
            "m_AtlasWidth": 32, "m_AtlasHeight": 16, "m_AtlasPadding": 5,
            "m_GlyphTable": [{"m_Index": 1, "m_AtlasIndex": 1,
                              "m_GlyphRect": dict(m_X=1, m_Y=1, m_Width=4, m_Height=4),
                              "m_Metrics": dict(m_Width=4, m_Height=4, m_HorizontalAdvance=5,
                                                m_HorizontalBearingX=0, m_HorizontalBearingY=4)}],
            "m_CharacterTable": [{"m_Unicode": ord("a"), "m_GlyphIndex": 1}],
            "m_AtlasTextures": [{"m_FileID": 0, "m_PathID": 10}, {"m_FileID": 0, "m_PathID": 11}],
        }
        bad_tree = {
            "m_Name": "BadSize", "m_FaceInfo": {"m_PointSize": 32},
            "m_AtlasWidth": 64, "m_AtlasHeight": 32, "m_AtlasPadding": 5,
            "m_GlyphTable": [{"m_Index": 1}],
            "m_CharacterTable": [{"m_Unicode": ord("a"), "m_GlyphIndex": 1}],
            "m_AtlasTextures": [{"m_FileID": 0, "m_PathID": 10}],
        }
        ext_tree = {
            "m_Name": "ExtTex", "m_FaceInfo": {"m_PointSize": 32},
            "m_AtlasWidth": 32, "m_AtlasHeight": 16, "m_AtlasPadding": 5,
            "m_GlyphTable": [{"m_Index": 1}],
            "m_CharacterTable": [{"m_Unicode": ord("a"), "m_GlyphIndex": 1}],
            "m_AtlasTextures": [{"m_FileID": 1, "m_PathID": 99}],
        }
        objs = []
        for tree in (old_tree, multi_tree, bad_tree, ext_tree):
            obj, af = mk_asset(tree["m_Name"], tree)
            af.objects = {10: tex1, 11: tex2}
            af.environment = SimpleNamespace(files={})
            objs.append(obj)
        fake_env = SimpleNamespace(objects=objs)
        with mock.patch.object(unity_tmp, "_unitypy",
                               return_value=SimpleNamespace(load=lambda *_: fake_env)):
            res = unity_tmp.verify(Path("dummy.bundle"), chars="a")
        self.assertEqual(res["OldTMP"], "")
        self.assertEqual(res["MultiTMP"], "")
        self.assertEqual(res["BadSize"], "atlas (32, 16) ≠ asset 64x32")
        self.assertIn("atlas w innym pliku", res["ExtTex"])

    def test_tiles_from_atlas_respects_replace_flag(self):
        helper = TmpAtlasTests()
        t = helper.asset()
        atlas = helper.atlas(t)
        base_tiles = tmp_atlas.render_tiles(helper.polish_font(), "ą", 40.0, 5)
        atlas, _ = tmp_atlas.patch(t, atlas, base_tiles)
        skipped_tiles, _ = tmp_atlas.tiles_from_atlas(t, atlas, "ą", replace=False)
        self.assertEqual(skipped_tiles, [])
        rebuilt_tiles, sources = tmp_atlas.tiles_from_atlas(t, atlas, "ą", replace=True)
        self.assertEqual([tl.char for tl in rebuilt_tiles], ["ą"])
        self.assertIn("ą", sources)

    def test_unity_game_cross_file_pptr_and_complete_external_source(self):
        from types import SimpleNamespace
        from unittest import mock

        from fontpl import unity_game

        complete_font = build_font()
        fix_face(complete_font, Options(chars="ą", twin_dirs=None))
        buf = io.BytesIO()
        complete_font.save(buf)
        raw_font = list(buf.getvalue())

        res_af = SimpleNamespace(name="resources.assets", externals=[], files={}, objects={})
        lvl_af = SimpleNamespace(name="level0", externals=[SimpleNamespace(path="resources.assets")],
                                 files={}, objects={})
        env_files = {"resources.assets": res_af, "level0": lvl_af}
        res_af.environment = SimpleNamespace(files=env_files)
        lvl_af.environment = SimpleNamespace(files=env_files)

        font_obj = SimpleNamespace(
            type=SimpleNamespace(name="Font"), path_id=10, assets_file=res_af,
            read=lambda: SimpleNamespace(m_Name="GameFont", m_FontData=raw_font),
        )
        fb_tree = {
            "m_Name": "FallbackTMP", "m_FaceInfo": {"m_PointSize": 32},
            "m_AtlasWidth": 32, "m_AtlasHeight": 32, "m_AtlasPadding": 5,
            "m_AtlasRenderMode": 4165, "m_AtlasPopulationMode": 1,
            "m_GlyphTable": [], "m_CharacterTable": [{"m_Unicode": ord("a"), "m_GlyphIndex": 1}],
        }
        fb_obj = SimpleNamespace(
            type=SimpleNamespace(name="MonoBehaviour"), path_id=30, assets_file=res_af,
            serialized_type=SimpleNamespace(node=None),
            read_typetree=lambda *_: fb_tree,
        )
        dyn_tree = {
            "m_Name": "LevelTMP", "m_FaceInfo": {"m_PointSize": 32},
            "m_AtlasWidth": 32, "m_AtlasHeight": 32, "m_AtlasPadding": 5,
            "m_AtlasRenderMode": 4165, "m_AtlasPopulationMode": 1,
            "m_GlyphTable": [], "m_CharacterTable": [{"m_Unicode": ord("a"), "m_GlyphIndex": 1}],
            "m_SourceFontFile": {"m_FileID": 1, "m_PathID": 10},
            "m_FallbackFontAssetTable": [{"m_FileID": 1, "m_PathID": 30}],
        }
        dyn_obj = SimpleNamespace(
            type=SimpleNamespace(name="MonoBehaviour"), path_id=20, assets_file=lvl_af,
            serialized_type=SimpleNamespace(node=None),
            read_typetree=lambda *_: dyn_tree,
        )
        res_af.objects = {10: font_obj, 30: fb_obj}
        lvl_af.objects = {20: dyn_obj}
        env = SimpleNamespace(objects=[font_obj, fb_obj, dyn_obj])
        file_map = {id(font_obj): "resources.assets", id(fb_obj): "resources.assets", id(dyn_obj): "level0"}

        def file_of(o):
            return file_map[id(o)]

        with mock.patch.object(unity_game, "_class_name", return_value="TMP_FontAsset"):
            _fonts, tmp_entries, _users = unity_game._scan_env(env, file_of, "ą")
        lvl_entry = [e for e in tmp_entries if e.name == "LevelTMP"][0]
        self.assertEqual(lvl_entry.source_font, "GameFont")
        self.assertEqual(lvl_entry.fallbacks, ["FallbackTMP"])

        rep = unity_game.FixReport()
        with mock.patch("fontpl.unity_tmp._class_name", return_value="TMP_FontAsset"):
            unity_game._fix_env(env, file_of, {"level0"}, "ą", (), rep)
        self.assertTrue(any("komplet liter" in a for a in rep.atlases), (rep.atlases, rep.problems))
        self.assertFalse(any("bez osadzonego fontu" in p for p in rep.problems), rep.problems)

    def test_lower_from_upper_replaces_clone_upper_and_verifies(self):
        # Font bez a..z, ale z atrapą Ą -> A w cmap
        font = build_font()
        for t in font["cmap"].tables:
            for ch in "acenosz":
                t.cmap.pop(ord(ch), None)
            t.cmap[ord("Ą")] = "A"
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "caps.ttf", Path(tmp) / "caps_pl.ttf"
            font.save(str(src))
            fix_file(src, dst, Options(chars="ą", twin_dirs=None, lower_from_upper=True))
            with TTFont(str(dst)) as out:
                self.assertEqual(status(out, "ą").state, State.OK)
                self.assertEqual(status(out, "Ą").state, State.OK)
                self.assertNotEqual(out.getBestCmap()[ord("ą")], "A")

    def test_quality_warnings_symmetric_ceil_uses_hhea_ascent(self):
        tall_s = _rects((50, 0, 440, 90), (50, 560, 440, 650), (50, 90, 150, 560))
        font = build_font(override={"s": tall_s})
        font["hhea"].ascent = 750
        font["OS/2"].usWinAscent = 1200  # większe niż hhea.ascent — surowszy próg hhea nadal ostrzega
        result = fix_face(font, Options(chars="ś", twin_dirs=None))
        self.assertIn("powyżej ascendera", "\n".join(result.warnings))

    def test_export_glyphs_deduplicates_chars(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "f.ttf"
            out = Path(tmp) / "glyphs"
            build_font().save(str(p))
            res = render.export_glyphs(p, out, 32, chars="aaąą")
            self.assertEqual([g.char for g in res], ["a"])
            meta = json.loads((out / "glyphs.json").read_text("utf-8"))
            self.assertEqual(len(meta["glyphs"]), 1)
            self.assertEqual(meta["skipped"], "ą")

    def test_verify_output_checks_dynamic_atlas_issues_when_fix_dynamic(self):
        from types import SimpleNamespace
        from unittest import mock

        from fontpl import unity_game

        tree = {
            "m_Name": "DynTMP", "m_FaceInfo": {"m_PointSize": 32},
            "m_AtlasPopulationMode": 1,
            "m_IsMultiAtlasTexturesEnabled": 0,
            "m_GlyphTable": [],
            "m_CharacterTable": [{"m_Unicode": ord("a"), "m_GlyphIndex": 1}],
            "m_AtlasTextures": [],
        }
        obj = SimpleNamespace(
            type=SimpleNamespace(name="MonoBehaviour"),
            path_id=1,
            read_typetree=lambda *_: tree,
        )
        fake_env = SimpleNamespace(objects=[obj])
        rep = unity_game.FixReport(files=["Game_Data/sharedassets0.assets"])
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            with mock.patch.object(unity_game, "_unitypy",
                                   return_value=SimpleNamespace(load=lambda *_: fake_env)):
                self.assertEqual(unity_game.verify_output(out_dir, rep, chars="a", fix_dynamic=False), [])
                problems = unity_game.verify_output(out_dir, rep, chars="a", fix_dynamic=True)
                self.assertEqual(len(problems), 1)
                self.assertIn("problem tekstury dynamicznej", problems[0])

    def test_initial_free_rects_rebuilds_only_when_missing(self):
        t_none = {
            "m_GlyphTable": [{"m_Index": 1, "m_AtlasIndex": 0,
                              "m_GlyphRect": {"m_X": 5, "m_Y": 5, "m_Width": 20, "m_Height": 12}}],
            "m_FreeGlyphRects": None,
        }
        rebuilt = tmp_atlas._initial_free_rects(t_none, 64, 64, 5)
        self.assertTrue(rebuilt)
        for r in rebuilt:
            self.assertFalse(tmp_atlas._intersects(r, {"m_X": 0, "m_Y": 0, "m_Width": 30, "m_Height": 22}))
        t_empty = dict(t_none, m_FreeGlyphRects=[])
        self.assertEqual(tmp_atlas._initial_free_rects(t_empty, 64, 64, 5), [])

    def test_lower_from_upper_only_mapping_drops_dsig_and_sets_os2(self):
        font = build_font(extra={"AacutePL": ("Ą", _rects((50, 0, 150, 680), (200, 720, 320, 820)))})
        for t in font["cmap"].tables:
            for ch in "acenosz":
                t.cmap.pop(ord(ch), None)
        dsig = newTable("DSIG")
        dsig.ulVersion, dsig.usFlag, dsig.usNumSigs, dsig.signatureRecords = 1, 0, 0, []
        font["DSIG"] = dsig
        font["OS/2"].ulCodePageRange1 = 0
        result = fix_face(font, Options(chars="ą", twin_dirs=None, lower_from_upper=True))
        self.assertTrue(result.changed)
        self.assertNotIn("DSIG", font)
        self.assertTrue(font["OS/2"].ulCodePageRange1 & (1 << 1))
        self.assertEqual(status(font, "ą").state, State.OK)


class OgonekAndAcuteHardeningTests(unittest.TestCase):
    """Regresje z krojów odręcznych i cienkich: odłączone/przerośnięte ogonki i kreski."""

    def test_detached_ogonek_is_detected_and_rebuilt(self):
        detached = SHAPES["a"] + _rects((320, -220, 410, -50))
        font = build_font(extra={"aogonek": ("ą", detached)})
        st = status(font, "ą")
        self.assertEqual(st.state, State.BROKEN_OGONEK)
        self.assertEqual(st.detail, "odłączony ogonek")

        result = fix_face(font, Options(chars="ą", twin_dirs=None))
        self.assertTrue(result.changed)
        font = roundtrip(font)
        self.assertEqual(status(font, "ą").state, State.OK)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        ours = g.glyph_path(glyphs, cmap[ord("ą")])
        base = g.glyph_path(glyphs, cmap[ord("a")])
        self.assertEqual(len(g.contours(ours)), len(g.contours(base)))

    def test_long_designer_ogonek_within_descenders_is_ok(self):
        long_ogonek = SHAPES["a"] + _rects((340, -280, 430, 15))  # 0,56 wysokości „a”, jak Bodoni Black
        p = _rects((60, -250, 150, 500), (60, 410, 460, 500))
        font = build_font(extra={"aogonek": ("ą", long_ogonek), "p": ("p", p)})
        self.assertEqual(status(font, "ą").state, State.OK)
        too_deep = SHAPES["a"] + _rects((340, -420, 430, 15))
        font = build_font(extra={"aogonek": ("ą", too_deep), "p": ("p", p)})
        self.assertEqual(status(font, "ą").detail, "przerośnięty ogonek")

    def test_oversized_ogonek_detected_and_cli_rebuild_ogonki_replaces_connected(self):
        oversized = SHAPES["a"] + _rects((340, -280, 430, 15))
        font = build_font(extra={"aogonek": ("ą", oversized)})
        st = status(font, "ą")
        self.assertEqual(st.state, State.BROKEN_OGONEK)
        self.assertEqual(st.detail, "przerośnięty ogonek")

        ok_ogonek = SHAPES["a"] + _rects((360, -140, 440, 15))
        src_font = build_font(extra={
            "aogonek": ("ą", ok_ogonek),
            "eogonek": ("ę", SHAPES["e"] + _rects((360, -140, 440, 15))),
            "Aogonek": ("Ą", SHAPES["A"] + _rects((450, -180, 540, 15))),
            "Eogonek": ("Ę", SHAPES["E"] + _rects((410, -180, 480, 15))),
        })
        self.assertEqual(status(src_font, "ą").state, State.OK)
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "hand.ttf"
            out = Path(tmp) / "out"
            src_font.save(str(src))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli_main(["napraw", str(src), "-o", str(out), "--bez-blizniaka",
                                 "--znaki", "ą", "--przebuduj-ogonki"])
            self.assertEqual(code, 0, buf.getvalue())
            self.assertIn("ogonek rysowany", buf.getvalue())

    def test_detached_donor_skipped_and_uppercase_scaled_for_lowercase(self):
        # Odłączony Aogonek jest odrzucany; połączony Eogonek w kroju o niskim x_height jest skalowany
        a_shape = _ring(60, 0, 420, 220) + _rects((340, 0, 420, 340), (60, 260, 420, 340))
        low_z = _rects((60, 0, 340, 90), (60, 260, 340, 340), (160, 90, 240, 260))
        big_detached = SHAPES["A"] + _rects((450, -260, 540, -60))
        big_connected = SHAPES["E"] + _rects((350, -240, 500, 15))
        font = build_font(override={"a": a_shape, "z": low_z},
                          extra={"Aogonek": ("Ą", big_detached), "Eogonek": ("Ę", big_connected)})
        result = fix_face(font, Options(chars="ą", twin_dirs=None))
        self.assertEqual(sources(result), {"ą": "ogonek z Ę"})
        font = roundtrip(font)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        ours = g.glyph_path(glyphs, cmap[ord("ą")])
        base = g.glyph_path(glyphs, cmap[ord("a")])
        self.assertEqual(len(g.contours(ours)), len(g.contours(base)))
        self.assertGreater(g.bounds(ours).y0, -140)

    def test_thin_handwritten_font_uses_ogonek_thin_and_proportional_depth(self):
        # stem = 26 (0.026 * upm < 0.055), niskie x_height = 350
        thin_l = _rects((60, 0, 86, 720))
        thin_a = _ring(60, 0, 340, 220, t=26) + _rects((314, 0, 340, 350), (60, 324, 340, 350))
        thin_n = _rects((60, 0, 86, 350), (314, 0, 340, 350), (60, 324, 340, 350))
        thin_i = _rects((60, 0, 86, 350), (60, 430, 86, 460))
        thin_t = _rects((20, 670, 520, 700), (255, 0, 285, 670))
        font = build_font(override={"l": thin_l, "a": thin_a, "n": thin_n, "i": thin_i, "T": thin_t})
        profile = FontProfile(font)
        self.assertFalse(profile.serif)
        self.assertLess(profile.stem / profile.upm, 0.055)
        self.assertIs(synth.ogonek_model(profile), synth.OGONEK_THIN)
        ogo = synth.ogonek(profile, "a")
        self.assertGreater(g.bounds(ogo).y0, -120)

    def test_asymmetric_handwritten_a_attaches_ogonek_to_right_leg(self):
        # Lewy brzuszek schodzi do y=-20, prawa noga kończy się wyżej na y=+30 (powyżej 4% wysokości)
        asym_a = _rects((60, -20, 200, 350), (60, 270, 420, 350), (340, 30, 420, 350))
        font = build_font(override={"a": asym_a})
        profile = FontProfile(font)
        _left, right, _y = synth.foot(profile, "a")
        self.assertGreater(right, profile.box("a").cx)
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
        ours = g.glyph_path(glyphs, cmap[ord("ą")])
        base = g.glyph_path(glyphs, cmap[ord("a")])
        self.assertEqual(len(g.contours(ours)), len(g.contours(base)))

    def test_colliding_and_oversized_acute_donors_are_rejected(self):
        # Przerośnięty dawca w é (height=260 > 0.48*500) + kolizyjny w Ó (y0=680 < O.y1=700)
        giant_acute = [[(240, 560), (320, 560), (420, 820), (340, 820)]]
        colliding_acute = [[(260, 680), (330, 680), (410, 820), (340, 820)]]
        font = build_font(grave=False, extra={
            "eacute": ("é", SHAPES["e"] + giant_acute),
            "Oacute": ("Ó", SHAPES["O"] + colliding_acute),
        })
        result = fix_face(font, Options(chars="ć", twin_dirs=None))
        self.assertEqual(methods(result), {"ć": "rysowany"})

    def test_detached_acute_preserves_same_winding_hole_in_base_o(self):
        # Obrys zewnętrzny i wewnętrzny O o tym samym kierunku nawinięcia (CCW + CCW)
        same_winding_o = [
            [(60, 0), (60, 700), (560, 700), (560, 0)],
            [(150, 90), (150, 610), (470, 610), (470, 90)],
        ]
        font = build_font(override={"O": same_winding_o}, extra={"acute": ("\u0301", ACUTE_WEDGE)})
        fix_face(font, Options(chars="Ó", twin_dirs=None))
        font = roundtrip(font)
        glyph_name = font.getBestCmap()[ord("Ó")]
        self.assertEqual(font["glyf"][glyph_name].numberOfContours, 3)


class TmpFormatTests(unittest.TestCase):
    """Jedno miejsce wiedzy o formacie TMP: skan gry i edycja atlasów widzą to samo."""

    OLD = {"m_Name": "OldTMP", "m_glyphInfoList": [{"id": 97}], "fallbackFontAssets": [],
           "m_fontInfo": {"AtlasWidth": 64, "AtlasHeight": 32, "Padding": 4, "PointSize": 24},
           "fontCreationSettings": {"renderMode": 2}}

    def test_sprite_atlas_is_not_a_font_asset(self):
        from fontpl import tmp_format
        sprite = {"m_GlyphTable": [], "m_CharacterTable": [], "m_SpriteInfoList": []}
        font = dict(sprite, m_FaceInfo={})
        self.assertFalse(tmp_format.is_font_asset(sprite))
        self.assertFalse(tmp_format.is_font_asset(set(sprite)))
        self.assertTrue(tmp_format.is_font_asset(font))
        self.assertTrue(tmp_format.is_font_asset({"m_glyphInfoList"}))
        self.assertFalse(tmp_format.is_font_asset(None))

    def test_game_scan_reports_old_format_like_tmp_list(self):
        from fontpl import tmp_format, unity_game
        entry = unity_game._tmp_entry(self.OLD, "level0", 5, "aą", {})
        self.assertTrue(entry.old_format)
        self.assertEqual(entry.render_mode, tmp_format.atlas_render_mode(self.OLD))
        self.assertEqual(entry.render_mode, 4118)  # renderMode 2 starego TMP = RASTER
        self.assertEqual((entry.atlas, entry.padding, entry.point_size), ("64x32", 4, 24.0))
        self.assertEqual(entry.missing, "ą")


class PreviewSheetTests(unittest.TestCase):
    """Jeden arkusz podglądu TMP dla ``tmp-podglad`` i ``unity-napraw``."""

    def test_rows_stack_and_unreadable_atlas_is_skipped_only_on_request(self):
        from unittest import mock

        import numpy as np

        from fontpl import unity_tmp
        good = unity_tmp.FontAsset("Dobry", 1, {}, None)
        bad = unity_tmp.FontAsset("Zly", 2, {}, None)

        def pages(asset):
            if asset is bad:
                raise ValueError("atlas w innym pliku")
            return [(np.zeros((8, 8), np.uint8), None, None, {})]

        with mock.patch.object(unity_tmp, "atlas_images", side_effect=pages), \
                mock.patch.object(unity_tmp.ta, "render_text", return_value=np.full((10, 30), 255, np.uint8)):
            sheet = unity_tmp.preview_sheet([good, good], "Zażółć", skip_unreadable=False)
            self.assertEqual(sheet.size, (50, 2 * (10 + 24) + 10))
            self.assertEqual(sheet.getpixel((10, 5 + 16)), 0)   # tusz napisu na białym tle
            self.assertIsNone(unity_tmp.preview_sheet([bad], "x", skip_unreadable=True))
            with self.assertRaises(ValueError):
                unity_tmp.preview_sheet([bad], "x")


if __name__ == "__main__":
    unittest.main()
