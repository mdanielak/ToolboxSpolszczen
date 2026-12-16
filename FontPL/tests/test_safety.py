import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image
from test_fontpl import build_font
from test_pixel_art import fixture

from fontpl import bitmap_checks, cli, fix, pixel_art, tmp_atlas, unity_game, unity_tmp


class SaveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "A.ttf"
        build_font().save(str(self.src))

    def test_batch_does_not_replace_later_input(self):
        other = self.root / "A_PL.ttf"
        build_font(kerning=False).save(str(other))
        original = other.read_bytes()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["napraw", str(self.src), str(other), "--znaki", "ą"]), 1)
        self.assertEqual(other.read_bytes(), original)

    def test_verify_failure_preserves_both_targets(self):
        for target in [self.src, self.root / "out.ttf"]:
            if target != self.src:
                target.write_bytes(b"previous")
            original = target.read_bytes()
            with patch.object(fix, "_verify", side_effect=RuntimeError("test")), self.assertRaises(RuntimeError):
                fix.fix_file(self.src, target, fix.Options(chars="ą", twin_dirs=None))
            self.assertEqual(target.read_bytes(), original)

    def test_skipped_letter_returns_partial_status(self):
        result = fix.FaceResult("Test", [], skipped=[("ą", "brak a")])
        with patch.object(cli, "fix_file", return_value=[result]), redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["napraw", str(self.src)]), 3)

    def test_failed_catalog_is_not_success(self):
        report = unity_game.FixReport(errors=["błędny CRC"])
        with (
            patch.object(unity_game, "fix_game", return_value=(unity_game.Scan("Data"), report)),
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(cli.main(["unity-napraw", "test", "-o", str(self.root)]), 1)
        self.assertIn("błędny CRC", (self.root / "FONT-raport.md").read_text(encoding="utf-8"))


class AtlasTests(unittest.TestCase):
    def test_invalid_mapping_metrics_rect_and_pixels(self):
        tree, image = fixture()
        glyph = tree["m_GlyphTable"][0]
        for obj, key, value in [
            (glyph, "m_Index", 9999),
            (glyph, "m_AtlasIndex", 9),
            (glyph["m_Metrics"], "m_Width", float("nan")),
            (glyph["m_GlyphRect"], "m_X", 31),
        ]:
            with patch.dict(obj, {key: value}):
                self.assertTrue(bitmap_checks.validate(tree, [image[..., 3]], "a"))
        self.assertTrue(bitmap_checks.validate(tree, [np.zeros((32, 32))], "a"))
        self.assertFalse(bitmap_checks.validate(tree, [image[..., 3]], "a"))

    def test_repeated_rebuild_keeps_one_cell(self):
        tree, image = fixture()
        for attempt in range(3):
            tiles, colors = pixel_art.tiles(tree, [image], "ą", "B")
            alpha, report = tmp_atlas.patch(tree, image[..., 3], tiles, replace=True)
            image = pixel_art.rgba_atlas(tree, image, alpha, colors, report.added)
            if not attempt:
                first = image.copy()
            self.assertEqual(len(tree["m_GlyphTable"]), 2)
            np.testing.assert_array_equal(image, first)

    def test_warning_after_rgb_change_and_collision(self):
        tree, image = fixture()
        tree["m_GlyphTable"][0]["m_Metrics"]["m_HorizontalAdvance"] = 1
        asset = unity_tmp.FontAsset("test", 1, tree, Mock())
        pages = [(image, Mock(image=Image.fromarray(image)), Mock(), {})]
        warnings = []
        with patch.object(unity_tmp, "atlas_images", return_value=pages):
            self.assertFalse(unity_tmp.check_asset(asset, "a", (0, b"changed"), warnings))
        self.assertTrue(any("RGBA" in w for w in warnings))
        self.assertTrue(any("kolizje" in w for w in warnings))

    def test_bright_inconsistent_accent(self):
        tree, image = fixture()
        image[-9:-1, 1:7] = (180, 180, 180, 255)
        tiles, colors = pixel_art.tiles(tree, [image], "ćń", "B")
        alpha, report = tmp_atlas.patch(tree, image[..., 3], tiles)
        colors["ć"][1:3, :, :3] = np.where(colors["ć"][1:3, :, :3] > 0, 255, 0)
        colors["ć"][1, 2, :] = (255, 255, 255, 255)
        atlas = pixel_art.rgba_atlas(tree, image, alpha, colors, report.added)
        warnings = bitmap_checks.warnings_for(tree, [atlas])
        self.assertTrue(any("jasność" in w for w in warnings), warnings)
        self.assertTrue(any("kształty" in w for w in warnings), warnings)
