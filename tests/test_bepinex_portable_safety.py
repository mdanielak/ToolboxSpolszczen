"""Regression tests for portable BepInEx ZIP safety and opt-in PL AssetBundles.

Tests use synthetic DLL bytes: they test archive creation, not Unity/BepInEx.
"""
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / '.agents/skills/package/templates/bepinex-portable/build.py'
spec = importlib.util.spec_from_file_location('portable_builder_safety', SCRIPT)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def case_sensitive_tmp():
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / 'Case'
        probe.write_bytes(b'')
        return not (Path(tmp) / 'case').exists()


CASE_SENSITIVE = case_sensitive_tmp()


class SafetyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.runtime = self.root / 'runtime'
        self.plugin = self.root / 'plugin'
        self.out = self.root / 'release.zip'
        self.write(self.runtime, 'BepInEx/core/BepInEx.dll', b'fake core')
        self.write(self.runtime, 'winhttp.dll', b'fake loader')
        self.write(self.runtime, 'doorstop_config.ini', b'enabled=true')
        self.write(self.plugin, 'MyMod/MyMod.dll', b'fake plugin')
        self.write(self.plugin, 'MyMod/data/pl.json', b'{"hello":"czesc"}')

    @staticmethod
    def write(root, relative, data):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def build(self, **kwargs):
        return builder.create(self.runtime, self.plugin, 'Gra', 'win-x64-mono', self.out, **kwargs)

    def test_reserved_readme_must_not_be_overwritten(self):
        self.write(self.runtime, 'CZYTAJ_MNIE.txt', b'original')
        with self.assertRaisesRegex(ValueError, 'Kolizja'):
            self.build()
        self.assertFalse(self.out.exists())

    def test_reserved_manifest_case_insensitive(self):
        self.write(self.runtime, 'MANIFEST.JSON', b'original')
        with self.assertRaisesRegex(ValueError, 'Kolizja'):
            self.build()

    def test_reserved_file_vs_directory_conflict(self):
        self.write(self.runtime, 'czytaj_mnie.TXT/child', b'original')
        with self.assertRaisesRegex(ValueError, 'Kolizja'):
            self.build()

    @unittest.skipUnless(CASE_SENSITIVE, 'Wymaga systemu plikow rozrozniajacego wielkosc liter')
    def test_runtime_case_collisions_refused(self):
        self.write(self.runtime, 'bepinex/CORE/bepinex.DLL', b'second core')
        with self.assertRaisesRegex(ValueError, 'kolizja nazw'):
            self.build()

    @unittest.skipUnless(CASE_SENSITIVE, 'Wymaga systemu plikow rozrozniajacego wielkosc liter')
    def test_plugin_case_collisions_refused(self):
        self.write(self.plugin, 'mymod/DATA/PL.JSON', b'second translation')
        with self.assertRaisesRegex(ValueError, 'kolizja nazw'):
            self.build()

    def test_plugin_cannot_override_runtime_case_insensitive(self):
        self.write(self.runtime, 'bepinex/PLUGINS/mymod/MYMOD.DLL', b'foreign')
        with self.assertRaisesRegex(ValueError, 'Kolizja pluginu'):
            self.build()

    def test_zip_file_directory_conflict_refused(self):
        # File cannot replace an existing on-disk directory; exercise the ZIP preflight directly.
        with self.assertRaisesRegex(ValueError, 'konflikt plik/katalog'):
            builder.validate_paths({'Foo': None, 'foo/a': None}, 'test')

    def test_bundle_rejected_without_opt_in(self):
        self.write(self.plugin, 'MyMod/assets/font-pl.bundle', b'custom PL font bundle')
        with self.assertRaisesRegex(ValueError, 'allow-pl-bundles'):
            self.build()

    def test_bundle_opt_in_accepts_scoped_plugin_asset(self):
        payload = b'own generated Polish asset'
        self.write(self.plugin, 'MyMod/assets/font-pl.bundle', payload)
        self.build(allow_pl_bundles=True)
        with zipfile.ZipFile(self.out) as z:
            self.assertEqual(z.read('BepInEx/plugins/MyMod/assets/font-pl.bundle'), payload)
            manifest = json.loads(z.read('manifest.json'))
            self.assertEqual(manifest['pl_asset_bundles'], ['BepInEx/plugins/MyMod/assets/font-pl.bundle'])
            self.assertEqual(len(z.namelist()), len({n.casefold() for n in z.namelist()}))

    def test_bundle_outside_plugin_assets_rejected_even_with_opt_in(self):
        self.write(self.plugin, 'Other.bundle', b'bad')
        with self.assertRaisesRegex(ValueError, 'musi być'):
            self.build(allow_pl_bundles=True)

    def test_bundle_requires_companion_mod_dll(self):
        self.write(self.plugin, 'StrayMod/assets/font-pl.bundle', b'bad')
        with self.assertRaisesRegex(ValueError, 'musi być'):
            self.build(allow_pl_bundles=True)

    def test_runtime_bundle_always_rejected(self):
        self.write(self.runtime, 'BepInEx/core/source.bundle', b'game asset')
        with self.assertRaisesRegex(ValueError, 'oryginalnego pliku gry'):
            self.build(allow_pl_bundles=True)

    def test_existing_part_is_not_overwritten_or_deleted(self):
        part = self.out.with_suffix('.zip.part')
        part.write_bytes(b'UNTOUCHABLE PART')
        with self.assertRaisesRegex(ValueError, 'roboczy już istnieje'):
            self.build()
        self.assertEqual(part.read_bytes(), b'UNTOUCHABLE PART')
        self.assertFalse(self.out.exists())

    def test_existing_part_symlink_target_is_not_modified(self):
        target = self.root / 'valuable.txt'
        target.write_bytes(b'KEEP')
        part = self.out.with_suffix('.zip.part')
        try:
            part.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest('symlinks unsupported here')
        with self.assertRaisesRegex(ValueError, 'roboczy już istnieje'):
            self.build()
        self.assertTrue(part.is_symlink())
        self.assertEqual(target.read_bytes(), b'KEEP')

    def test_failed_write_does_not_leave_part(self):
        with mock.patch.object(builder.zipfile.ZipFile, 'writestr', side_effect=OSError('disk full')):
            with self.assertRaisesRegex(OSError, 'disk full'):
                self.build()
        self.assertFalse(self.out.exists())
        self.assertFalse(self.out.with_suffix('.zip.part').exists())

    def test_racing_final_output_is_not_replaced(self):
        def racing_link(_src, dst):
            Path(dst).write_bytes(b'OTHER BUILD')
            raise FileExistsError('final already exists')
        with mock.patch.object(builder.os, 'link', side_effect=racing_link):
            with self.assertRaises(FileExistsError):
                self.build()
        self.assertEqual(self.out.read_bytes(), b'OTHER BUILD')
        self.assertFalse(self.out.with_suffix('.zip.part').exists())


if __name__ == '__main__':
    unittest.main()
