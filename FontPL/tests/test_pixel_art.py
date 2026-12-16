"""Regresje małych bitmap z ciemnym obrysem, bez zasobów gry."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image

from fontpl import pixel_art as px
from fontpl import unity_tmp
from fontpl.fix import Options


def fixture():
    image = np.zeros((32, 32, 4), dtype=np.uint8)
    image[-10:, :8] = (0, 0, 0, 255)
    image[-9:-1, 1:7] = (240, 186, 60, 255)
    image[-2, 6] = (165, 121, 51, 255)
    rect = dict(m_X=0, m_Y=0, m_Width=8, m_Height=10)
    metrics = dict(
        m_Width=8.0, m_Height=10.0, m_HorizontalAdvance=9.0, m_HorizontalBearingX=0.0, m_HorizontalBearingY=9.0
    )
    glyph = dict(m_Index=1, m_Metrics=metrics, m_GlyphRect=rect, m_AtlasIndex=0, m_Scale=1.0)
    chars = [dict(m_Unicode=ord(c), m_GlyphIndex=1) for c in "aeAEclnoszCLNOSZéŁ"]
    tree = dict(
        m_AtlasHeight=32,
        m_AtlasWidth=32,
        m_AtlasPadding=0,
        m_AtlasRenderMode=4122,
        m_GlyphTable=[glyph],
        m_CharacterTable=chars,
        m_UsedGlyphRects=[rect],
        m_FreeGlyphRects=[],
        m_AtlasTextures=[dict(m_PathID=1)],
    )
    return tree, image


class BitmapTests(unittest.TestCase):
    def test_roundtrip_color_growth_and_advance(self):
        tree, image = fixture()
        asset = unity_tmp.FontAsset("Bitmap", 1, tree, Mock())
        texture = Mock(image=Image.fromarray(image), m_StreamData=None)
        pages = [(image, texture, Mock(), {"m_PathID": 1})]
        with patch.object(unity_tmp, "atlas_images", return_value=pages):
            result = unity_tmp.patch_asset(Mock(objects=[]), asset, None, px.POLISH, replace=True)
        self.assertEqual(len(result.report.added), 18)
        self.assertEqual(result.report.sources["ć"], "pixel-art B")
        atlas = np.asarray(texture.set_image.call_args.args[0])
        self.assertGreater(len(atlas), len(image))
        np.testing.assert_array_equal(atlas[-10:, :8], image[-10:, :8])
        for glyph in tree["m_GlyphTable"][1:]:
            self.assertGreater(glyph["m_Metrics"]["m_HorizontalAdvance"], 0)
            cell = px.glyph_image([atlas], glyph)
            self.assertTrue(np.any(np.all(cell == (0, 0, 0, 255), axis=2)))
            self.assertTrue(np.any(np.all(cell == (240, 186, 60, 255), axis=2)))

    def test_short_accents_and_contour(self):
        tree, image = fixture()
        _, glyphs = px.tiles(tree, [image], "ćńóśźĆŃÓŚŹ", "B")
        for glyph in glyphs.values():
            self.assertEqual(np.count_nonzero(glyph[:4, :, 0]), 3)
            for y, x in zip(*np.nonzero(glyph[:4, :, 0])):
                self.assertTrue(glyph[y - 1 : y + 2, x - 1 : x + 2, 3].all())

    def test_donor_and_foot(self):
        image = np.zeros((10, 6, 4), dtype=np.uint8)
        image[1, 2:4] = 255
        image[4:, 2:4] = 255
        self.assertEqual(px.accent(image).shape, (1, 2))
        self.assertEqual(px.ogonek(image[..., 3] > 0), {(2, 10), (2, 11), (3, 11)})

    def test_adaptive_hook_and_small_bitmap(self):
        tree, image = fixture()
        _, old = px.tiles(tree, [image], px.POLISH, "B")
        _, small = px.tiles(tree, [image], px.POLISH, "B", adaptive_marks=True)
        for char in old:
            np.testing.assert_array_equal(old[char], small[char])
        core = np.ones((24, 16), dtype=bool)
        for char in px.VOWELS:
            hook = px.hook(core, char, 2)
            self.assertGreater(max(y for x, y in hook), 25)
            self.assertTrue(any(y == 24 and 0 <= x < 16 for x, y in hook))
            seen = {next(iter(hook))}
            while more := (px.outline_points(seen) & hook):
                seen.update(more)
            self.assertEqual(seen, hook)

    def test_dot_preserves_donor_shading(self):
        source = np.zeros((10, 6, 4), dtype=np.uint8)
        source[1, 2:4] = [(151, 110, 75, 120), (240, 200, 145, 255)]
        source[4:, 2:4] = 255
        mask, colors = px.accent(source, colors=True)
        base = source[4:]
        core = base[..., 3] > 0
        out, _, _ = px.add_mark(base, core, core, "ż", 255, 0, donor=mask, donor_colors=colors)
        np.testing.assert_array_equal(out[1, 2:4], source[1, 2:4])

    def test_compare_reads_texture_once_without_packing(self):
        from unittest.mock import PropertyMock

        tree, image = fixture()
        asset = unity_tmp.FontAsset("Bitmap", 1, tree, Mock())
        texture = Mock()
        getter = PropertyMock(return_value=Image.fromarray(image))
        type(texture).image = getter
        with patch.object(unity_tmp, "_resolve") as resolve, patch.object(px.ta, "patch") as pack:
            resolve.return_value.read.return_value = texture
            px.compare([asset])
        getter.assert_called_once()
        pack.assert_not_called()

    def test_variants_and_profile(self):
        tree, image = fixture()
        asset = unity_tmp.FontAsset("Bitmap", 1, tree, Mock())
        pages = [(image, Mock(image=Image.fromarray(image)), Mock(), {"m_PathID": 1})]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "profile.json"
            path.write_text(json.dumps({"Bitmap": "C"}), encoding="utf-8")
            opts = Options(pixel_profiles=px.profiles(path))
            path.write_text('{"Bitmap":"X"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                px.profiles(path)
        with patch.object(unity_tmp, "atlas_images", return_value=pages):
            self.assertGreater(px.compare([asset]).height, 0)
            self.assertEqual(len(tree["m_GlyphTable"]), 1)
            result = unity_tmp.patch_asset(Mock(objects=[]), asset, None, "ś", options=opts)
            self.assertEqual(result.report.sources["ś"], "pixel-art C")
