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


header = load('pl_header', ROOT / '.agents/skills/deprecated-spolszcz-header-jpg/scripts/create_header.py')
bepinex = load('bepinex_builder', ROOT / '.agents/skills/package/templates/bepinex-portable/build.py')


class PolishHeaderTests(unittest.TestCase):
    @staticmethod
    def assert_flag(test, out, box):
        x0, y0, x1, y1 = box
        cx = (x0 + x1) // 2
        top = out.getpixel((cx, y0 + (y1 - y0) // 4))
        bottom = out.getpixel((cx, y1 - (y1 - y0) // 4))
        test.assertTrue(all(c > 220 for c in top), top)  # biały u góry
        test.assertGreater(bottom[0], 180)  # czerwony na dole
        test.assertLess(bottom[1], 80)

    def test_fallback_blur_keeps_original_and_flag_after_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            img = Image.new('RGB', (800, 400), (45, 105, 155))
            ImageDraw.Draw(img).rectangle((100, 250, 400, 330), fill='yellow')  # „tytuł”
            img.save(root / 'original.png')
            # Oryginał trafia na środek kwadratu 800×800 (przesunięcie y = 200).
            src, pl, source_size, pl_size, box = header.create(
                root / 'original.png', 'Żółw Łąka', root / 'package', flag_after_title='100,450,400,530')
            self.assertEqual(src.name, 'ZolwLaka_header.jpeg')
            self.assertEqual(source_size, (800, 400))
            self.assertEqual(pl_size, (800, 800))
            with Image.open(pl) as out:
                self.assertEqual(out.format, 'JPEG')
                self.assertEqual(out.getpixel((250, 490)), (255, 255, 0))  # tytuł nienaruszony
                self.assertGreater(box[0], 400)  # flaga za tytułem
                self.assertLess(abs((box[1] + box[3]) / 2 - 490), 3)  # na środku wysokości tytułu
                self.assert_flag(self, out, box)
            with Image.open(src) as orig:
                self.assertEqual(orig.size, (800, 400))
            with self.assertRaises(ValueError):
                header.create(root / 'original.png', 'Żółw Łąka', root / 'package')

    def test_square_ai_source_gets_flag_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new('RGB', (900, 900), (30, 160, 90)).save(root / 'ai.png')
            Image.new('RGB', (616, 353), (10, 10, 10)).save(root / 'orig.png')
            src, pl, source_size, pl_size, box = header.create(
                root / 'ai.png', 'Gra', root, square=True, original=root / 'orig.png', flag_at='600,300,60')
            self.assertEqual(source_size, (616, 353))
            self.assertEqual(pl_size, (900, 900))
            self.assertEqual(box, (600, 300, 696, 360))
            with Image.open(pl) as out:
                self.assertLessEqual(
                    max(abs(a - b) for a, b in zip(out.getpixel((100, 800)), (30, 160, 90), strict=True)), 3,
                )
                self.assert_flag(self, out, box)

    def test_square_mode_rejects_non_square_and_flag_outside(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new('RGB', (800, 400)).save(root / 'wide.png')
            with self.assertRaises(ValueError):
                header.create(root / 'wide.png', 'Gra', root, square=True)
            Image.new('RGB', (500, 500)).save(root / 'sq.png')
            with self.assertRaises(ValueError):
                header.create(root / 'sq.png', 'Gra', root, square=True, flag_at='480,10,50')

    def test_square_ai_restores_original_pixels_over_redrawn_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orig = Image.new('RGB', (600, 300), (40, 90, 160))
            ImageDraw.Draw(orig).rectangle((150, 100, 450, 180), fill=(250, 220, 60))  # „tytuł”
            ImageDraw.Draw(orig).ellipse((40, 180, 120, 290), fill=(90, 40, 30))
            orig.save(root / 'orig.png')
            # „AI”: oryginał powiększony 1,25x, przesunięty, a tytuł przerysowany
            big = orig.resize((750, 375))
            ai = Image.new('RGB', (750, 750), (60, 120, 180))
            ai.paste(big, (0, 190))
            ImageDraw.Draw(ai).rectangle((200, 300, 560, 400), fill=(10, 200, 10))
            ai.save(root / 'ai.png')
            notes = []
            _, pl, _, _, _ = header.create(root / 'ai.png', 'Gra', root / 'package', square=True,
                                           original=root / 'orig.png', flag_at='20,20,40', notes=notes)
            self.assertTrue(any('przywrócony' in n for n in notes), notes)
            with Image.open(pl) as out:
                pixel = out.getpixel((375, 190 + 175))  # środek tytułu
                self.assertLess(max(abs(a - b) for a, b in zip(pixel, (250, 220, 60), strict=True)), 12, pixel)

    def test_square_ai_without_match_warns_instead_of_pretending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new('RGB', (500, 500), (0, 255, 0)).save(root / 'ai.png')
            noise = Image.effect_noise((400, 200), 90).convert('RGB')
            noise.save(root / 'orig.png')
            notes = []
            header.create(root / 'ai.png', 'Gra', root, square=True, original=root / 'orig.png',
                          flag_at='20,20,40', notes=notes)
            self.assertTrue(any('NIE są chronione' in n for n in notes), notes)

    def test_two_line_title_and_flag_on_left_when_no_room(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            img = Image.new('RGB', (616, 353), (45, 105, 155))
            img.save(root / 'original.png')
            # dwie linie tytułu, druga kończy się przy prawej krawędzi kwadratu 616
            _, pl, _, _, box = header.create(root / 'original.png', 'Gra', root / 'p',
                                             flag_after_title='300,200,600,340', title_lines=2)
            self.assertLess(box[2], 300)  # flaga po lewej
            line_h = 70
            self.assertLess(abs((box[3] - box[1]) - line_h * header.FLAG_TO_LINE), 2)
            self.assertLess(abs((box[1] + box[3]) / 2 - (340 - line_h / 2)), 2)

    def test_jpeg_original_is_copied_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new('RGB', (616, 353), (45, 105, 155)).save(root / 'h.jpg', quality=80)
            src, _, _, _, _ = header.create(root / 'h.jpg', 'Gra', root / 'p', flag_at='20,20,40')
            self.assertEqual(src.read_bytes(), (root / 'h.jpg').read_bytes())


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
