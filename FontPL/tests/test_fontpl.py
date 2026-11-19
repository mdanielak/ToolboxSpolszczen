"""Testy FontPL na syntetycznym foncie (bez fontów systemowych).

Uruchom: python -m unittest discover -s tests
"""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import geometry as g  # noqa: E402
from fontpl.fix import Options, fix_face, fix_file  # noqa: E402
from fontpl.inspect import State, report, status  # noqa: E402
from fontpl.polish import ALL  # noqa: E402

UPM = 1000
STEM = 90


def _rects(*boxes):
    return [[(x0, y0), (x0, y1), (x1, y1), (x1, y0)] for x0, y0, x1, y1 in boxes]


def _ring(x0, y0, x1, y1, t=STEM):
    """Prostokąt z otworem: obrys zgodnie z zegarem, otwór przeciwnie (TrueType)."""
    outer = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    inner = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
    return [outer, inner]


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


def build_font(cff: bool = False, fake_aogonek: bool = False, kerning: bool = True) -> TTFont:
    order = [".notdef", "space"] + list(SHAPES)
    fb = FontBuilder(UPM, isTTF=not cff)
    fb.setupGlyphOrder(order)
    cmap = {ord(c): n for c, n in CHARS.items()} | {0x20: "space"}
    if fake_aogonek:
        cmap[ord("ą")] = "a"  # atrapa: ą narysowane jak a
    fb.setupCharacterMap(cmap)
    advances = {n: (UPM // 2 if n in (".notdef", "space") else 520 if n.islower() else 600)
                for n in order}
    if cff:
        charstrings = {}
        for name in order:
            pen = T2CharStringPen(advances[name], None)
            # CFF: obrys przeciwnie do zegara, otwory zgodnie
            for contour in SHAPES.get(name, []):
                pts = contour[::-1]
                pen.moveTo(pts[0])
                for pt in pts[1:]:
                    pen.lineTo(pt)
                pen.closePath()
            charstrings[name] = pen.getCharString()
        fb.setupCFF("Test-Regular", {}, charstrings, {})
        metrics = {}
        for name in order:
            xs = [x for c in SHAPES.get(name, []) for x, _ in c]
            metrics[name] = (advances[name], min(xs) if xs else 0)
    else:
        glyphs = {}
        for name in order:
            pen = TTGlyphPen(None)
            for contour in SHAPES.get(name, []):
                pen.moveTo(contour[0])
                for pt in contour[1:]:
                    pen.lineTo(pt)
                pen.closePath()
            glyphs[name] = pen.glyph()
        fb.setupGlyf(glyphs)
        metrics = {n: (advances[n], glyphs[n].xMin if hasattr(glyphs[n], "xMin") else 0) for n in order}
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-300)
    fb.setupNameTable({"familyName": "FontPL Test", "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-300, usWinAscent=900, usWinDescent=300,
                sxHeight=500, sCapHeight=700)
    fb.setupPost()
    if kerning:
        addOpenTypeFeaturesFromString(fb.font, "feature kern { pos T a -80; pos a v -30; } kern;")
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

    def test_new_letters_inherit_kerning_of_base(self):
        font = build_font()
        fix_face(font, Options(chars="ą", twin_dirs=None))
        font = roundtrip(font)
        new = font.getBestCmap()[ord("ą")]
        self.assertEqual(pair_value(font, "T", new), pair_value(font, "T", "a"))
        self.assertEqual(pair_value(font, new, "v"), pair_value(font, "a", "v"))

    def test_marks_sit_where_they_belong(self):
        font = build_font()
        fix_face(font, Options(twin_dirs=None))
        glyphs, cmap = font.getGlyphSet(), font.getBestCmap()

        def mark(char, base):
            return g.bounds(g.difference(g.glyph_path(glyphs, cmap[ord(char)]),
                                         g.glyph_path(glyphs, cmap[ord(base)])))

        self.assertGreater(mark("ć", "c").y0, 500)             # kreska nad literą
        self.assertLess(mark("ą", "a").y0, -100)               # ogonek pod linią bazową
        self.assertGreater(mark("ą", "a").cx, 260)             # po prawej stronie litery
        dot = mark("ż", "z")
        self.assertAlmostEqual(dot.cy, 645, delta=5)          # kropka ż = kropka i
        bar = mark("ł", "l")
        self.assertTrue(bar.y0 < 720 * 0.6 < bar.y1 + 60)      # kreska ł w połowie wysokości

    def test_file_roundtrip_and_nothing_to_do(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "t.ttf", Path(tmp) / "out" / "t.ttf"
            build_font().save(str(src))
            fix_file(src, dst, Options(twin_dirs=None))
            again = fix_file(dst, Path(tmp) / "again.ttf", Options(twin_dirs=None))
            self.assertFalse(any(r.changed for r in again))
            self.assertFalse((Path(tmp) / "again.ttf").exists())


if __name__ == "__main__":
    unittest.main()
