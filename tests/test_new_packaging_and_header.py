"""Regression tests for square Polish headers and BepInEx portable packaging."""
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


header = load('pl_header', ROOT / '.opencode/skills/game-header-pl/scripts/create_header.py')
bepinex = load('bepinex_builder', ROOT / '.opencode/skills/package/templates/bepinex-portable/build.py')


class PolishHeaderTests(unittest.TestCase):
    def test_landscape_preserves_title_and_flag_and_square(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            img = Image.new('RGB', (800, 400), (45, 105, 155))
            draw = ImageDraw.Draw(img)
            draw.rectangle((240, 140, 570, 250), fill='yellow')
            img.save(root / 'original.png')
            src, pl, source_size, pl_size = header.create(root / 'original.png', 'Żółw Łąka', root / 'package')
            self.assertEqual(src.name, 'ZolwLaka_header.jpeg')
            self.assertEqual(source_size, (800, 400))
            self.assertEqual(pl_size, (800, 800))
            with Image.open(pl) as out:
                self.assertEqual(out.size, (800, 800))
                self.assertEqual(out.format, 'JPEG')
                self.assertEqual(out.getpixel((400, 400)), (255, 255, 0))  # original logo
                self.assertGreater(out.getpixel((720, 85))[0], 220)  # white stripe
                self.assertGreater(out.getpixel((720, 115))[0], 160)  # red stripe
                self.assertLess(out.getpixel((720, 115))[1], 90)
            with self.assertRaises(ValueError):
                header.create(root / 'original.png', 'Żółw Łąka', root / 'package')

    def test_almost_square_not_covered_by_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            img = Image.new('RGB', (600, 585), (210, 30, 40))
            img.save(root / 'original.png')
            _src, pl, _w, (side, _) = header.create(root / 'original.png', 'Almost Square', root)
            with Image.open(pl) as out:
                self.assertEqual(out.size, (side, side))
                self.assertGreater(side, 600)
                self.assertLessEqual(max(abs(a-b) for a,b in zip(out.getpixel((side//2, side//2)), (210, 30, 40))), 3)


class PortableOverlayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.rt = self.root / 'BepInEx-runtime'
        (self.rt / 'BepInEx/core').mkdir(parents=True)
        (self.rt / 'BepInEx/core/BepInEx.dll').write_bytes(b'bepinex runtime stub')
        (self.rt / 'winhttp.dll').write_bytes(b'doorstop stub')
        (self.rt / 'doorstop_config.ini').write_text('[General]\nenabled=true\n')
        self.plugin = self.root / 'plugin'
        (self.plugin / 'data').mkdir(parents=True)
        (self.plugin / 'PolishMod.dll').write_bytes(b'compiled plugin stub')
        (self.plugin / 'data/pl.json').write_text('{"hello":"Witaj"}')

    def test_zip_has_runtime_and_plugin_and_manifest(self):
        target = self.root / 'distribution/game_PL_RC1.zip'
        result, log, count = bepinex.create(self.rt, self.plugin, 'Test Game', 'win-x64-mono', target)
        self.assertEqual(result, target)
        self.assertTrue(log.is_file())
        self.assertGreaterEqual(count, 5)
        with zipfile.ZipFile(target) as z:
            self.assertIsNone(z.testzip())
            names = set(z.namelist())
            self.assertIn('BepInEx/core/BepInEx.dll', names)
            self.assertIn('BepInEx/plugins/PolishMod.dll', names)
            self.assertIn('BepInEx/plugins/data/pl.json', names)
            self.assertIn('winhttp.dll', names)
            self.assertNotIn('Game.exe', names)
            manifest = json.loads(z.read('manifest.json'))
            self.assertIn('winhttp.dll', manifest['files'])
        with self.assertRaisesRegex(ValueError, 'istnieje'):
            bepinex.create(self.rt, self.plugin, 'Test Game', 'win-x64-mono', target)

    def test_missing_bootstrap_fails(self):
        (self.rt / 'winhttp.dll').unlink()
        with self.assertRaisesRegex(ValueError, 'winhttp.dll'):
            bepinex.create(self.rt, self.plugin, 'Test Game', 'win-x64-mono', self.root / 'out.zip')

    def test_game_executable_rejected(self):
        (self.rt / 'Game.exe').write_bytes(b'game')
        with self.assertRaisesRegex(ValueError, 'oryginalnego pliku gry'):
            bepinex.create(self.rt, self.plugin, 'Test Game', 'win-x64-mono', self.root / 'out.zip')

    def test_no_plugin_dll_rejected(self):
        (self.plugin / 'PolishMod.dll').unlink()
        with self.assertRaisesRegex(ValueError, 'Brak DLL pluginu'):
            bepinex.create(self.rt, self.plugin, 'Test Game', 'win-x64-mono', self.root / 'out.zip')


if __name__ == '__main__':
    unittest.main()
