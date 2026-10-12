"""Sztuczne gry w TMPDIR; uruchamiane pliki pochodzą z końcowego ZIP."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / '.opencode/skills/package/templates/copy-installer'


def digest(data):
    return hashlib.sha256(data).hexdigest()


@unittest.skipUnless(sys.platform == 'linux', 'Testy wykonawcze Bash wymagają Linux')
class CopyInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='copy-installer-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.game = self.root / 'Gra żółć [test]'
        self.game.mkdir()
        (self.game / 'Game.exe').write_bytes(b'fake game, not executable')
        (self.game / 'Data').mkdir()
        (self.game / 'Data/tekst PL.txt').write_bytes(b'first unknown version')
        self.payload = self.root / 'integrated'
        (self.payload / 'Data').mkdir(parents=True)
        (self.payload / 'Data/tekst PL.txt').write_text('Zażółć gęślą jaźń', encoding='utf-8')
        (self.payload / 'Data/new.txt').write_bytes(b'new file')
        self.config = dict(title="Test gry 'PL'", slug='test-game', version='0.1-rc1',
                           app_id='123456789', markers=['Game.exe'], process_names=[],
                           files=['Data/tekst PL.txt', 'Data/new.txt'])
        self.readme = self.root / 'readme.txt'
        self.readme.write_text('Sztuczna paczka do testów.', encoding='utf-8')
        self.home = self.root / 'home'
        self.home.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), XDG_DATA_HOME=str(self.home / 'data'),
                        TMPDIR=str(self.root), NO_COLOR='1', TOOLBOX_NO_PAUSE='1')
        self.number = 0

    @property
    def state(self):
        return self.game / '.test-game-pl'

    def build(self, ok=True):
        self.number += 1
        cfg = self.root / f'config{self.number}.json'
        cfg.write_text(json.dumps(self.config), encoding='utf-8')
        output = self.root / f'dist{self.number}'
        result = subprocess.run([sys.executable, '-B', str(TEMPLATE / 'build.py'),
                                 '--config', str(cfg), '--payload', str(self.payload),
                                 '--readme', str(self.readme), '--output', str(output)],
                                capture_output=True, text=True, env=self.env, timeout=30)
        logs = list(self.root.glob(f'dist{self.number}-build-*.log'))
        self.assertEqual(len(logs), 1, result.stdout + result.stderr)
        log = logs[0].read_text(encoding='utf-8')
        self.assertEqual(log, result.stdout)
        self.assertIn(str(logs[0]), result.stdout)
        if not ok:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('BŁĄD budowy:', log)
            self.assertNotIn('Budowa zakończona sukcesem', log)
            self.assertFalse(output.exists())
            self.assertFalse(output.with_suffix('.zip').exists())
            return result
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('Budowa zakończona sukcesem.', log)
        extracted = self.root / f'extracted{self.number}'
        with zipfile.ZipFile(output.with_suffix('.zip')) as z:
            self.assertIsNone(z.testzip())
            z.extractall(extracted)
        return extracted / output.name

    def run_installer(self, release, *args, ok=True, automatic=False, env=None):
        command = ['bash', str(release / 'instaluj.sh')]
        if not automatic:
            command += ['--game', str(self.game)]
        result = subprocess.run(command + list(args), input='', capture_output=True,
                                text=True, env=env or self.env, timeout=30)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn('zakończona sukcesem', result.stdout)
        logs = list(release.glob('*.log'))
        self.assertTrue(logs)
        text = ''.join(p.read_text() for p in logs)
        self.assertIn('Log:', result.stdout)
        self.assertNotIn('\x1b', text)
        return result

    def test_per_file_progress_and_log(self):
        release = self.build()
        for args, messages in (
                ((), ['Instaluję: Data/tekst PL.txt', 'Zainstalowano: Data/tekst PL.txt',
                      'Instaluję: Data/new.txt', 'Zainstalowano: Data/new.txt']),
                ((), ['Bez zmian: Data/tekst PL.txt', 'Bez zmian: Data/new.txt']),
                (('--uninstall',), ['Przywracam: Data/tekst PL.txt', 'Przywrócono: Data/tekst PL.txt',
                                    'Usuwam dodany plik: Data/new.txt', 'Usunięto dodany plik: Data/new.txt'])):
            previous = set(release.glob('*.log'))
            result = self.run_installer(release, *args)
            logs = set(release.glob('*.log')) - previous
            self.assertEqual(len(logs), 1)
            log = logs.pop().read_text(encoding='utf-8-sig')
            for message in messages:
                self.assertIn(message, result.stdout)
                self.assertIn(message, log)
            self.assertIn('[1/2]', result.stdout)
            self.assertIn('[2/2]', result.stdout)
            if messages[0].startswith('Bez zmian'):
                self.assertNotIn('Instaluję:', result.stdout)
                self.assertNotIn('Zainstalowano:', result.stdout)
            else:
                for start, done in zip(messages[::2], messages[1::2]):
                    self.assertLess(result.stdout.index(start), result.stdout.index(done))

    def test_cycle_repeat_and_uninstall_without_payload(self):
        release = self.build()
        self.run_installer(release)
        target = self.game / 'Data/tekst PL.txt'
        self.assertEqual(target.read_bytes(), (self.payload / 'Data/tekst PL.txt').read_bytes())
        inode = target.stat().st_ino
        first = (self.state / 'base/Data/tekst PL.txt').read_bytes()
        self.run_installer(release)
        self.assertEqual(inode, target.stat().st_ino)
        self.assertEqual(first, b'first unknown version')
        shutil.rmtree(release / 'GameFiles')
        self.run_installer(release, '--uninstall')
        self.assertEqual(target.read_bytes(), first)
        self.assertFalse((self.game / 'Data/new.txt').exists())
        self.run_installer(release, '--uninstall')
        self.assertTrue((self.state / 'base/Data/tekst PL.txt').exists())

    def test_overwrite_any_version_and_changed_file_set(self):
        first = self.build()
        self.run_installer(first)
        (self.game / 'Data/tekst PL.txt').write_bytes(b'foreign mod')
        self.config['version'] = '0.0-older'
        self.config['files'] = ['Data/tekst PL.txt', 'third.txt']
        (self.payload / 'Data/tekst PL.txt').write_bytes(b'older translation')
        (self.payload / 'third.txt').write_bytes(b'third')
        second = self.build()
        self.run_installer(second)
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'older translation')
        self.assertTrue(any(p.read_bytes() == b'foreign mod' for p in
                            (self.state / 'operations').glob('*/before/Data/tekst PL.txt')))
        self.assertTrue((self.game / 'Data/new.txt').exists())
        self.run_installer(second, '--uninstall')
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'first unknown version')
        self.assertFalse((self.game / 'third.txt').exists())
        self.assertFalse((self.game / 'Data/new.txt').exists())

    def test_payload_preflight(self):
        for kind in ('missing', 'corrupt', 'extra', 'symlink'):
            with self.subTest(kind=kind):
                release = self.build()
                p = release / 'GameFiles/Data/new.txt'
                if kind == 'missing': p.unlink()
                elif kind == 'corrupt': p.write_bytes(b'bad')
                elif kind == 'extra': (release / 'GameFiles/extra').write_bytes(b'extra')
                else:
                    p.unlink()
                    p.symlink_to(self.payload / 'Data/new.txt')
                self.run_installer(release, ok=False)
                self.assertFalse(self.state.exists())
                self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'first unknown version')

    def test_target_symlink_and_hardlink(self):
        release = self.build()
        target = self.game / 'Data/tekst PL.txt'
        outside = self.root / 'outside'
        target.rename(outside)
        target.symlink_to(outside)
        self.run_installer(release, ok=False)
        self.assertEqual(outside.read_bytes(), b'first unknown version')
        target.unlink()
        os.link(outside, target)
        self.run_installer(release)
        self.assertEqual(outside.read_bytes(), b'first unknown version')

    def test_changed_file_blocks_uninstall_not_install(self):
        release = self.build()
        self.run_installer(release)
        (self.game / 'Data/new.txt').write_bytes(b'user modification')
        self.run_installer(release, '--uninstall', ok=False)
        self.assertEqual((self.game / 'Data/new.txt').read_bytes(), b'user modification')
        self.run_installer(release)

    def test_corrupt_backup_blocks_overwrite(self):
        release = self.build()
        self.run_installer(release)
        (self.state / 'base/Data/tekst PL.txt').write_bytes(b'broken')
        self.run_installer(release, ok=False)
        self.run_installer(release, '--uninstall', ok=False)
        self.assertEqual((self.game / 'Data/new.txt').read_bytes(), b'new file')

    def test_lock_and_symlink_state(self):
        release = self.build()
        self.state.mkdir()
        (self.state / 'lock').mkdir()
        self.run_installer(release, ok=False)
        self.assertTrue((self.state / 'lock').exists())
        (self.state / 'lock').rmdir()
        self.state.rmdir()
        outside = self.root / 'external-state'
        outside.mkdir()
        self.state.symlink_to(outside, target_is_directory=True)
        self.run_installer(release, ok=False)
        self.assertEqual(list(outside.iterdir()), [])

    def steam(self, name, flatpak=False):
        steam = self.home / ('.var/app/com.valvesoftware.Steam/data/Steam' if flatpak else '.local/share/Steam')
        (steam / 'steamapps').mkdir(parents=True, exist_ok=True)
        library = self.root / name
        game = library / 'steamapps/common/Inny katalog żółć'
        shutil.copytree(self.game, game)
        (library / 'steamapps/appmanifest_123456789.acf').write_text(
            '"AppState"\n{\n"appid" "123456789"\n"installdir" "Inny katalog żółć"\n}\n')
        escaped = str(library).replace('\\', '\\\\').replace('"', '\\"')
        vdf = steam / 'steamapps/libraryfolders.vdf'
        vdf.write_text('"libraryfolders"\n{\n"0"\n{\n"path" "' + escaped + '"\n}\n}\n')
        return game, vdf

    def test_steam_additional_library_flatpak_and_no_match(self):
        release = self.build()
        self.run_installer(release, automatic=True, ok=False)
        game, _ = self.steam('Biblioteka "PL"', flatpak=True)
        self.run_installer(release, automatic=True)
        self.assertTrue((game / 'Data/new.txt').exists())
        self.assertFalse(self.state.exists())

    def test_multiple_steam_and_invalid_explicit(self):
        release = self.build()
        game1, vdf1 = self.steam('one')
        game2, _ = self.steam('two', flatpak=True)
        self.run_installer(release, automatic=True, ok=False)
        self.run_installer(release, '--game', str(self.root / 'wrong'), automatic=True, ok=False)
        self.assertFalse((game1 / 'Data/new.txt').exists())
        self.assertFalse((game2 / 'Data/new.txt').exists())

    def test_manifest_traversal_and_duplicate_rejected(self):
        release = self.build()
        self.state.mkdir()
        for text in ('-\t../outside\n', '-\tData/a\n-\tdata/A\n', 'nothash\tData/a\n'):
            (self.state / 'base.tsv').write_text(text)
            self.run_installer(release, ok=False)
        self.assertFalse((self.game / 'Data/new.txt').exists())

    def test_file_modes_preserved(self):
        release = self.build()
        target = self.game / 'Data/tekst PL.txt'
        target.chmod(0o751)
        self.run_installer(release)
        self.assertEqual(target.stat().st_mode & 0o777, 0o751)
        self.run_installer(release, '--uninstall')
        self.assertEqual(target.stat().st_mode & 0o777, 0o751)

    def test_rollback_on_second_rename_failure(self):
        release = self.build()
        tools = self.root / 'bin'
        tools.mkdir()
        real_mv = shutil.which('mv')
        wrapper = tools / 'mv'
        wrapper.write_text('#!/bin/bash\nfor arg; do\n'
                           ' case "$arg" in */new/Data/new.txt) echo "symulowany błąd zapisu" >&2; exit 9;; esac\ndone\n'
                           f'exec "{real_mv}" "$@"\n')
        wrapper.chmod(0o755)
        env = dict(self.env, PATH=str(tools) + os.pathsep + os.environ['PATH'])
        result = self.run_installer(release, ok=False, env=env)
        self.assertIn('Cofam podmiany', result.stdout)
        self.assertIn('Instaluję: Data/new.txt', result.stdout)
        self.assertNotIn('Zainstalowano:', result.stdout)
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'first unknown version')
        self.assertFalse((self.game / 'Data/new.txt').exists())
        self.assertFalse((self.state / 'lock').exists())
        self.run_installer(release)

    def test_rollback_failure_keeps_lock(self):
        release = self.build()
        tools = self.root / 'bin'
        tools.mkdir()
        wrapper = tools / 'mv'
        wrapper.write_text('#!/bin/bash\nfor arg; do\n'
                           ' case "$arg" in */new/Data/new.txt|*/rollback-*) exit 9;; esac\ndone\n'
                           f'exec "{shutil.which("mv")}" "$@"\n')
        wrapper.chmod(0o755)
        env = dict(self.env, PATH=str(tools) + os.pathsep + os.environ['PATH'])
        self.run_installer(release, ok=False, env=env)
        self.assertTrue((self.state / 'lock').exists())
        self.run_installer(release, ok=False)

    def test_process_blocks_without_prompt(self):
        executable = self.root / 'toolbox-fake'
        shutil.copyfile(shutil.which('sleep'), executable)
        executable.chmod(0o755)
        process = subprocess.Popen([str(executable), '30'])
        self.addCleanup(process.wait)
        self.addCleanup(process.terminate)
        self.config['process_names'] = ['toolbox-fake']
        release = self.build()
        result = self.run_installer(release, ok=False)
        self.assertIn('Gra jest uruchomiona', result.stdout)
        self.assertFalse(self.state.exists())

    def test_prepare_failure_does_not_replace_game(self):
        release = self.build()
        tools = self.root / 'bin'
        tools.mkdir()
        wrapper = tools / 'cp'
        wrapper.write_text('#!/bin/bash\necho "symulowany brak miejsca" >&2\nexit 1\n')
        wrapper.chmod(0o755)
        env = dict(self.env, PATH=str(tools) + os.pathsep + os.environ['PATH'])
        self.run_installer(release, ok=False, env=env)
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'first unknown version')
        self.assertFalse((self.game / 'Data/new.txt').exists())
        self.assertFalse((self.state / 'lock').exists())

    def test_config_rejects_unsafe_names_and_symlink_source(self):
        original = self.config['files']
        for names in (['../outside'], ['/absolute'], ['x', 'X'], ['x', 'x/y'],
                      ['Data/CON.txt'], ['.test-game-pl/base.tsv'], ['a\tb']):
            with self.subTest(names=names):
                self.config['files'] = names
                self.build(ok=False)
        self.config['files'] = original
        p = self.payload / 'Data/new.txt'
        p.unlink()
        p.symlink_to(self.game / 'Game.exe')
        self.build(ok=False)

    def test_generated_encodings_syntax_and_no_overwrite(self):
        release = self.build()
        self.assertTrue((release / 'instaluj.ps1').read_bytes().startswith(b'\xef\xbb\xbf'))
        self.assertIn(b'\r\n', (release / 'instaluj.bat').read_bytes())
        for name in ('instaluj.sh', 'odinstaluj.sh'):
            result = subprocess.run(['bash', '-n', str(release / name)], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('@@CONFIG@@', (release / 'instaluj.ps1').read_text(encoding='utf-8-sig'))
        # Generator nie usuwa istniejącej wersji.
        self.number = 0
        result = self.build_existing()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.root / 'dist1.zip').is_file())

    def build_existing(self):
        return subprocess.run([sys.executable, '-B', str(TEMPLATE / 'build.py'),
                               '--config', str(self.root / 'config1.json'), '--payload', str(self.payload),
                               '--readme', str(self.readme), '--output', str(self.root / 'dist1')],
                              capture_output=True, text=True, env=self.env, timeout=30)


class BuildLogTests(unittest.TestCase):
    setUp = CopyInstallerTests.setUp
    build = CopyInstallerTests.build
    build_existing = CopyInstallerTests.build_existing

    def test_success_log_is_outside_release_and_zip(self):
        release = self.build()
        log = next(self.root.glob('dist1-build-*.log')).read_text(encoding='utf-8')
        for index, name in enumerate(self.config['files'], 1):
            self.assertIn(f'[{index}/2] Pakuję: {name}...', log)
            self.assertIn(f'[{index}/2] Spakowano: {name}', log)
        self.assertIn('Sprawdzam ZIP', log)
        self.assertIn(str(self.root / 'dist1.zip'), log)
        self.assertFalse(list(release.rglob('*.log')))
        with zipfile.ZipFile(self.root / 'dist1.zip') as z:
            self.assertFalse(any(name.endswith('.log') for name in z.namelist()))

    def test_missing_payload_has_failure_log(self):
        (self.payload / 'Data/new.txt').unlink()
        self.build(ok=False)

    def test_missing_and_malformed_config_have_failure_logs(self):
        for malformed in (False, True):
            with self.subTest(malformed=malformed):
                if malformed:
                    (self.root / 'config1.json').write_text('{invalid', encoding='utf-8')
                previous = set(self.root.glob('dist1-build-*.log'))
                result = self.build_existing()
                self.assertNotEqual(result.returncode, 0)
                logs = set(self.root.glob('dist1-build-*.log')) - previous
                self.assertEqual(len(logs), 1)
                log = logs.pop().read_text(encoding='utf-8')
                self.assertEqual(log, result.stdout)
                self.assertIn('BŁĄD budowy:', log)
                self.assertNotIn('sukcesem', log)
                self.assertFalse((self.root / 'dist1').exists())
                self.assertFalse((self.root / 'dist1.zip').exists())

    def test_existing_release_gets_separate_failure_log(self):
        self.build()
        archive = self.root / 'dist1.zip'
        before = archive.read_bytes()
        logs = {p: p.read_bytes() for p in self.root.glob('dist1-build-*.log')}
        result = self.build_existing()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('BŁĄD budowy:', result.stdout)
        self.assertNotIn('sukcesem', result.stdout)
        self.assertEqual(archive.read_bytes(), before)
        self.assertEqual(len(list(self.root.glob('dist1-build-*.log'))), 2)
        for path, data in logs.items():
            self.assertEqual(path.read_bytes(), data)

    def test_unavailable_output_parent_uses_temp_log(self):
        self.build()
        blocked = self.root / 'not-a-directory'
        blocked.write_bytes(b'keep')
        result = subprocess.run([sys.executable, '-B', str(TEMPLATE / 'build.py'),
                                 '--config', str(self.root / 'config1.json'), '--payload', str(self.payload),
                                 '--readme', str(self.readme), '--output', str(blocked / 'dist2')],
                                capture_output=True, text=True, env=self.env, timeout=30)
        self.assertNotEqual(result.returncode, 0)
        logs = list(self.root.glob('copy-build-*.log'))
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0].read_text(encoding='utf-8'), result.stdout)
        self.assertIn('BŁĄD budowy:', result.stdout)
        self.assertEqual(blocked.read_bytes(), b'keep')


@unittest.skipUnless(os.name == 'nt' and shutil.which('powershell'), 'Wymagany Windows PowerShell 5.1')
class PowerShellCopySmokeTests(unittest.TestCase):
    setUp = CopyInstallerTests.setUp
    state = CopyInstallerTests.state
    build = CopyInstallerTests.build
    test_cycle_repeat_and_uninstall_without_payload = CopyInstallerTests.test_cycle_repeat_and_uninstall_without_payload
    test_overwrite_any_version_and_changed_file_set = CopyInstallerTests.test_overwrite_any_version_and_changed_file_set
    test_changed_file_blocks_uninstall_not_install = CopyInstallerTests.test_changed_file_blocks_uninstall_not_install
    test_corrupt_backup_blocks_overwrite = CopyInstallerTests.test_corrupt_backup_blocks_overwrite

    def run_installer(self, release, *args, ok=True, automatic=False, env=None):
        command = ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                   str(release / 'instaluj.ps1'), '-GamePath', str(self.game)]
        if '--uninstall' in args:
            command.append('-Uninstall')
        result = subprocess.run(command, input='', capture_output=True, text=True,
                                errors='replace', env=env or self.env, timeout=60)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn('sukcesem', result.stdout)
        self.assertTrue(list(release.glob('*.log')))
        return result


if __name__ == '__main__':
    unittest.main()
