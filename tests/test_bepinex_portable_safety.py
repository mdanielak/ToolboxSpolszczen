"""Regression tests for portable BepInEx ZIP safety and opt-in PL AssetBundles.

Tests use synthetic DLL bytes: they test archive creation, not Unity/BepInEx.
"""
import importlib.util
import json
import os
import shutil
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


README = ('Gra — spolszczenie\n\nZnane ograniczenia/decyzje\n- brak\n\n'
          '-----\nAutor: Brodacz. Spolszczenie powstało przy użyciu AI.\n')


@unittest.skipUnless(shutil.which('bash') and (os.name != 'nt' or 'git' in shutil.which('bash').casefold()),
                     'Wymagany bash (Linux lub Git Bash)')
class InstallerPackageTests(unittest.TestCase):
    """Paczka BepInEx z instalatorem kopiującym: instalacja i odinstalowanie na sztucznej grze."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.runtime, self.plugin = self.root / 'runtime', self.root / 'plugin'
        SafetyTests.write(self.runtime, 'BepInEx/core/BepInEx.dll', b'core 5.4')
        SafetyTests.write(self.runtime, 'doorstop_config.ini', b'enabled=true')
        SafetyTests.write(self.runtime, 'run_bepinex.sh', b'#!/bin/sh\nexec "$@"\n')
        SafetyTests.write(self.plugin, 'MyMod/MyMod.dll', b'plugin PL')
        self.readme = self.root / 'CZYTAJ_MNIE.txt'
        self.readme.write_text(README, encoding='utf-8')
        self.game = self.root / 'Gra żółć'
        (self.game / 'ToolboxBepTest_Data').mkdir(parents=True)
        (self.game / 'ToolboxBepTest.x86_64').write_bytes(b'game')
        # inny mod już zainstalował BepInEx z własną konfiguracją
        SafetyTests.write(self.game, 'doorstop_config.ini', b'user config')
        SafetyTests.write(self.game, 'BepInEx/plugins/OtherMod.dll', b'other mod')

    def build(self, platform='linux-x64-mono'):
        return builder.create_installer(
            self.runtime, self.plugin, 'Gra', platform, self.root / 'dist/Gra_PL_1.0',
            slug='gra-test', version='1.0', markers=['ToolboxBepTest.x86_64', 'ToolboxBepTest_Data'],
            readme=self.readme, log=lambda *_: None)

    def run_installer(self, release, uninstall=False):
        import subprocess
        env = dict(os.environ, HOME=str(self.root / 'home'), TOOLBOX_NO_PAUSE='1')
        script = release / ('odinstaluj.sh' if uninstall else 'instaluj.sh')
        result = subprocess.run(['bash', str(script), '--game', str(self.game)], capture_output=True,
                                text=True, encoding='utf-8', env=env, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_package_layout(self):
        folder, archive, count = self.build()
        self.assertEqual(count, 4)
        names = sorted(p.name for p in folder.iterdir())
        self.assertEqual(names, ['CZYTAJ_MNIE.txt', 'GameFiles', 'instaluj.bat', 'instaluj.ps1', 'instaluj.sh',
                                 'manifest.json', 'odinstaluj.bat', 'odinstaluj.ps1', 'odinstaluj.sh'])
        manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
        self.assertIn('BepInEx/plugins/MyMod/MyMod.dll', manifest['files'])
        with zipfile.ZipFile(archive) as z:
            self.assertIn('Gra_PL_1.0/GameFiles/BepInEx/plugins/MyMod/MyMod.dll', z.namelist())

    def test_install_backs_up_existing_bepinex_and_uninstall_restores_it(self):
        folder, _archive, _ = self.build()
        self.assertIn('./run_bepinex.sh %command%', self.run_installer(folder))
        self.assertEqual((self.game / 'BepInEx/plugins/MyMod/MyMod.dll').read_bytes(), b'plugin PL')
        self.assertEqual((self.game / 'doorstop_config.ini').read_bytes(), b'enabled=true')
        self.assertTrue(__import__('os').access(self.game / 'run_bepinex.sh', __import__('os').X_OK))
        self.assertEqual((self.game / 'BepInEx/plugins/OtherMod.dll').read_bytes(), b'other mod')
        self.assertNotIn('%command%', self.run_installer(folder, uninstall=True))
        self.assertEqual((self.game / 'doorstop_config.ini').read_bytes(), b'user config')
        self.assertFalse((self.game / 'BepInEx/plugins/MyMod/MyMod.dll').exists())
        self.assertFalse((self.game / 'run_bepinex.sh').exists())
        self.assertEqual((self.game / 'BepInEx/plugins/OtherMod.dll').read_bytes(), b'other mod')

    def test_windows_package_installed_from_bash_explains_proton_options(self):
        (self.runtime / 'run_bepinex.sh').unlink()
        SafetyTests.write(self.runtime, 'winhttp.dll', b'doorstop')
        folder, _archive, _ = self.build('win-x64-mono')
        command = 'WINEDLLOVERRIDES="winhttp=n,b" %command%'
        self.assertIn(command, self.run_installer(folder))
        log = next(folder.glob('instalator-*.log')).read_text(encoding='utf-8')
        self.assertIn(command, log)

    def test_safety_checks_still_apply(self):
        SafetyTests.write(self.plugin, 'Other.bundle', b'game asset')
        with self.assertRaisesRegex(ValueError, 'AssetBundle'):
            self.build()


if __name__ == '__main__':
    unittest.main()
