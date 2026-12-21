"""Prosty instalator kopiujący: budowa paczki i scenariusze gracza na sztucznej grze.

Uruchamiane instalatory pochodzą z końcowego ZIP. Testy Bash działają na Linux
(oraz w Git Bash na Windows), testy PowerShell tylko na Windows.
"""
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / '.agents/skills/package/templates/copy-installer'
SLUG = 'test-game'
# Unikalne znaczniki: automatyczne wyszukiwanie nie trafi na prawdziwą grę.
MARKERS = ['ToolboxTestGame.exe', 'ToolboxTestGame_Data']


def bash_usable():
    bash = shutil.which('bash')
    if not bash:
        return False
    # Na Windows tylko Git Bash; System32\bash.exe to WSL z innym systemem plików.
    return os.name != 'nt' or 'git' in bash.casefold()


VALID_README = ('Sztuczna paczka do testów.\n\nZnane ograniczenia/decyzje\n- brak\n\n'
                '-----\nAutor: Brodacz. Spolszczenie powstało przy użyciu AI.\n')

class Fixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='copy-installer-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.game = self.root / 'Gra żółć [test]'
        (self.game / 'ToolboxTestGame_Data').mkdir(parents=True)
        (self.game / 'ToolboxTestGame.exe').write_bytes(b'exe v1')
        (self.game / 'Data').mkdir()
        (self.game / 'Data/tekst PL.txt').write_bytes(b'EN original')
        self.originals = self.root / 'originals'
        shutil.copytree(self.game, self.originals)
        self.payload = self.root / 'integrated'
        (self.payload / 'Data').mkdir(parents=True)
        (self.payload / 'Data/tekst PL.txt').write_text('Zażółć gęślą jaźń', encoding='utf-8')
        (self.payload / 'Data/new.txt').write_bytes(b'new file')
        self.config = dict(title="Test gry 'PL'", slug=SLUG, version='0.1-rc1', markers=MARKERS,
                           files=['Data/tekst PL.txt', 'Data/new.txt'],
                           version_check=['ToolboxTestGame.exe'])
        self.readme = self.root / 'readme.txt'
        self.readme.write_text(VALID_README, encoding='utf-8')
        self.home = self.root / 'home'
        self.home.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), TOOLBOX_NO_PAUSE='1', PYTHONIOENCODING='utf-8')
        self.number = 0

    @property
    def state(self):
        return self.game / f'.{SLUG}-pl'

    def build_command(self, number, originals=True):
        command = [sys.executable, '-B', str(TEMPLATE / 'build.py'),
                   '--config', str(self.root / f'config{number}.json'), '--payload', str(self.payload),
                   '--readme', str(self.readme), '--output', str(self.root / f'dist{number}')]
        return command + (['--originals', str(self.originals)] if originals else [])

    def build(self, ok=True, originals=True):
        self.number += 1
        (self.root / f'config{self.number}.json').write_text(json.dumps(self.config), encoding='utf-8')
        output = self.root / f'dist{self.number}'
        result = subprocess.run(self.build_command(self.number, originals), capture_output=True,
                                text=True, encoding='utf-8', env=self.env, timeout=60)
        logs = list(self.root.glob(f'dist{self.number}-build-*.log'))
        self.assertEqual(len(logs), 1, result.stdout + result.stderr)
        log = logs[0].read_text(encoding='utf-8')
        self.assertEqual(log, result.stdout)
        if not ok:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('BŁĄD budowy:', log)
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


class BuildTests(Fixture):
    def test_files_cannot_use_game_folder_uninstaller_name(self):
        name = f'Odinstaluj-Spolszczenie-{SLUG}.bat'
        (self.payload / name).write_bytes(b'x')
        self.config['files'] = self.config['files'] + [name]
        self.assertIn('zarezerwowana', self.build(ok=False).stdout)

    def test_launch_options_reject_multiline_text(self):
        self.config['launch_options'] = 'first\nsecond'
        self.build(ok=False)

    def test_release_layout_encodings_and_version_hash(self):
        release = self.build()
        names = sorted(p.name for p in release.iterdir())
        self.assertEqual(names, ['CZYTAJ_MNIE.txt', 'GameFiles', 'instaluj.bat', 'instaluj.ps1', 'instaluj.sh',
                                 'odinstaluj.bat', 'odinstaluj.ps1', 'odinstaluj.sh'])
        ps1 = (release / 'instaluj.ps1').read_bytes()
        self.assertTrue(ps1.startswith(b'\xef\xbb\xbf'))
        self.assertIn(b'\r\n', (release / 'instaluj.bat').read_bytes())
        expected = hashlib.sha256(b'exe v1').hexdigest()
        for name in ('instaluj.ps1', 'instaluj.sh'):
            text = (release / name).read_text(encoding='utf-8-sig')
            self.assertNotIn('@@CONFIG@@', text)
            self.assertIn(expected, text)
            # Tylko suma pliku do sprawdzenia wersji, nie sumy payloadu.
            self.assertEqual(text.count(expected), 1)
        self.assertEqual((release / 'GameFiles/Data/tekst PL.txt').read_text(encoding='utf-8'), 'Zażółć gęślą jaźń')

    def test_readme_rules_are_enforced(self):
        """Stopka, sekcja „Znane ograniczenia/decyzje” i zwykły tekst - inaczej budowa odmawia."""
        footer = '-----\nAutor: Brodacz. Spolszczenie powstało przy użyciu AI.\n'
        for text in ('Opis.\n\nZnane ograniczenia/decyzje\n- brak\n',              # brak stopki
                     'Opis.\n\n' + footer,                                        # brak sekcji
                     '# Tytuł\n\nZnane ograniczenia/decyzje\n- brak\n\n' + footer,  # Markdown
                     'Opis **ważny**.\n\nZnane ograniczenia/decyzje\n\n' + footer,
                     VALID_README + 'dopisek\n'):                                  # coś po stopce
            with self.subTest(text=text[:30]):
                self.readme.write_text(text, encoding='utf-8')
                self.build(ok=False)
        self.readme.write_text(VALID_README, encoding='utf-8')
        self.build()

    def test_toolbox_template_passes_rules_once_filled(self):
        template = (TEMPLATE.parent / 'CZYTAJ_MNIE.txt').read_text(encoding='utf-8')
        import re
        filled = re.sub(r'\{\{[^}]*\}\}', 'x', template)
        self.readme.write_text(filled, encoding='utf-8')
        self.build()

    def test_version_check_limits(self):
        self.config['version_check'] = ['ToolboxTestGame.exe', 'Data/tekst PL.txt', 'a', 'b']
        self.build(ok=False)
        self.config['version_check'] = ['ToolboxTestGame.exe']
        self.build(ok=False, originals=False)
        self.config['version_check'] = ['missing.exe']
        self.build(ok=False)
        self.config['version_check'] = []
        self.build(originals=False)

    def test_config_rejects_unsafe_names(self):
        for names in (['../outside'], ['/absolute'], ['x', 'X'], ['x', 'x/y'],
                      ['Data/CON.txt'], [f'.{SLUG}-pl/added.txt'], ['a\tb']):
            with self.subTest(names=names):
                self.config['files'] = names
                self.build(ok=False)

    def test_exclude_markers_reject_unsafe_and_conflicting_paths(self):
        for names in ('Demo/demo.txt', ['../outside'], ['Demo', 'demo'],
                      [MARKERS[0]], ['Data']):
            with self.subTest(names=names):
                self.config['exclude_markers'] = names
                self.build(ok=False)

    def test_keep_existing_must_be_listed_in_files(self):
        self.config['keep_existing'] = ['Data/inny.txt']
        self.assertIn('keep_existing', self.build(ok=False).stdout)

    def test_legacy_fields_are_ignored(self):
        self.config.update(app_id='123', process_names=['Game.exe'])
        self.build()
        log = next(self.root.glob('dist1-build-*.log')).read_text(encoding='utf-8')
        self.assertIn('ignorowane', log)

    def test_success_log_is_outside_release_and_zip(self):
        release = self.build()
        log = next(self.root.glob('dist1-build-*.log')).read_text(encoding='utf-8')
        for index, name in enumerate(self.config['files'], 1):
            self.assertIn(f'[{index}/2] Pakuję: {name}...', log)
        self.assertIn('Sprawdzam ZIP', log)
        self.assertFalse(list(release.rglob('*.log')))

    def test_missing_payload_has_failure_log(self):
        (self.payload / 'Data/new.txt').unlink()
        self.build(ok=False)

    def test_existing_release_is_not_overwritten(self):
        self.build()
        archive = self.root / 'dist1.zip'
        before = archive.read_bytes()
        result = subprocess.run(self.build_command(1), capture_output=True, text=True, encoding='utf-8',
                                env=self.env, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('BŁĄD budowy:', result.stdout)
        self.assertEqual(archive.read_bytes(), before)
        self.assertEqual(len(list(self.root.glob('dist1-build-*.log'))), 2)

    def test_zip_rename_failure_rolls_back_output_dir(self):
        import importlib.util
        from unittest import mock

        spec = importlib.util.spec_from_file_location('copy_build_mod', TEMPLATE / 'build.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cfg = self.root / 'config_rollback.json'
        cfg.write_text(json.dumps(self.config), encoding='utf-8')
        output = self.root / 'dist_rollback'
        orig_rename = Path.rename

        def flaky_rename(path_self, target):
            if Path(target).suffix == '.zip':
                raise OSError('symulowany błąd zapisu ZIP')
            return orig_rename(path_self, target)

        with mock.patch.object(Path, 'rename', flaky_rename):
            with self.assertRaises(OSError):
                mod.build(cfg, self.payload, self.readme, output, self.originals, log=lambda _msg: None)
        self.assertFalse(output.exists())
        self.assertFalse(output.with_suffix('.zip').exists())


class PlayerScenarios:
    """Scenariusze wspólne dla Bash i PowerShell; podklasa definiuje play()."""

    def play(self, release, game=None, uninstall=False, answers=''):
        raise NotImplementedError

    def check(self, result, code=0):
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def last_log(self, release):
        logs = sorted(release.glob('instalator-*.log'), key=lambda p: p.stat().st_mtime_ns)
        self.assertTrue(logs, 'Brak logu w folderze instalatora')
        return logs[-1].read_text(encoding='utf-8-sig')

    def test_install_reinstall_uninstall(self):
        release = self.build()
        out = self.check(self.play(release, self.game))
        log = self.last_log(release)
        self.assertIn('[1/2] Instaluję: Data/tekst PL.txt', log)
        self.assertIn('Instalacja zakończona pomyślnie', log)
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_text(encoding='utf-8'), 'Zażółć gęślą jaźń')
        self.assertEqual((self.state / 'base/Data/tekst PL.txt').read_bytes(), b'EN original')
        self.assertEqual((self.state / 'added.txt').read_text(encoding='utf-8').split(),
                         ['Data/new.txt', f'odinstaluj-spolszczenie-{SLUG}{self.LAUNCHER}'])
        self.assertIn('Log:', out)
        self.assertNotIn('%command%', out)
        # Ponowna instalacja nie nadpisuje kopii oryginału.
        self.check(self.play(release, self.game))
        self.assertEqual((self.state / 'base/Data/tekst PL.txt').read_bytes(), b'EN original')
        self.check(self.play(release, self.game, uninstall=True))
        self.assertIn('Odinstalowanie zakończone pomyślnie', self.last_log(release))
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')
        self.assertFalse((self.game / 'Data/new.txt').exists())
        self.assertFalse(self.state.exists())

    def test_uninstall_without_payload_and_after_game_update(self):
        release = self.build()
        self.check(self.play(release, self.game))
        shutil.rmtree(release / 'GameFiles')
        (self.game / 'Data/tekst PL.txt').write_bytes(b'changed by game update')
        self.check(self.play(release, self.game, uninstall=True))
        # Nowszy plik gry zostaje: stara kopia cofnęłaby część gry do poprzedniej wersji.
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'changed by game update')
        log = self.last_log(release)
        self.assertIn('Zostawiam plik z nowszej wersji gry: Data/tekst PL.txt', log)
        self.assertIn('Sprawdź spójność plików gry', log)
        self.assertFalse((self.game / 'Data/new.txt').exists())
        self.assertFalse(self.state.exists())

    def test_uninstall_after_store_already_restored_originals(self):
        release = self.build()
        self.check(self.play(release, self.game))
        (self.game / 'Data/tekst PL.txt').write_bytes(b'EN original')  # np. sprawdzenie spójności w Steam
        self.check(self.play(release, self.game, uninstall=True))
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')
        self.assertNotIn('nowszej wersji gry', self.last_log(release))

    def test_uninstall_restores_file_deleted_from_game(self):
        release = self.build()
        self.check(self.play(release, self.game))
        (self.game / 'Data/tekst PL.txt').unlink()
        self.check(self.play(release, self.game, uninstall=True))
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')

    def test_uninstall_restores_file_dropped_from_newer_release(self):
        first = self.build()
        self.check(self.play(first, self.game))
        self.config['files'] = ['Data/new.txt']
        second = self.build()
        self.check(self.play(second, self.game))
        self.check(self.play(second, self.game, uninstall=True))
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')

    def test_keep_existing_preserves_player_settings(self):
        self.config['keep_existing'] = ['Data/new.txt']
        release = self.build()
        self.check(self.play(release, self.game))
        self.assertEqual((self.game / 'Data/new.txt').read_bytes(), b'new file')
        (self.game / 'Data/new.txt').write_bytes(b'player settings')
        self.check(self.play(release, self.game))
        self.assertEqual((self.game / 'Data/new.txt').read_bytes(), b'player settings')
        self.check(self.play(release, self.game, uninstall=True))
        self.assertFalse((self.game / 'Data/new.txt').exists())

    def test_reinstall_after_game_update_refreshes_backup(self):
        self.config['version_check'] = ['Data/tekst PL.txt']
        release = self.build()
        self.check(self.play(release, self.game))
        (self.game / 'Data/tekst PL.txt').write_bytes(b'EN v2')  # aktualizacja gry nadpisała tłumaczenie
        self.check(self.play(release, self.game, answers='t\n'))
        log = self.last_log(release)
        self.assertIn('różni się od wersji', log)
        self.assertIn('odświeżam kopię oryginału', log)
        self.assertEqual((self.state / 'base/Data/tekst PL.txt').read_bytes(), b'EN v2')
        self.check(self.play(release, self.game, uninstall=True))
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN v2')
        self.assertEqual(list(self.game.rglob('*.pl-tmp')), [])

    def test_package_extracted_into_game_folder(self):
        release = self.build()
        for item in release.iterdir():
            (shutil.copytree if item.is_dir() else shutil.copy2)(item, self.game / item.name)
        self.check(self.play(self.game))
        self.assertEqual((self.game / 'Data/new.txt').read_bytes(), b'new file')

    def test_prompt_retries_bad_path_and_strips_quotes(self):
        release = self.build()
        out = self.check(self.play(release, answers=f'{self.root / "nie-ma"}\n"{self.game}"\n'))
        self.assertIn('To nie jest folder gry', self.last_log(release))
        self.assertEqual((self.game / 'Data/new.txt').read_bytes(), b'new file')
        self.assertTrue(out)

    def test_prompt_empty_answer_cancels(self):
        release = self.build()
        self.check(self.play(release, answers='\n'), code=2)
        self.assertIn('Anulowano', self.last_log(release))
        self.assertFalse(self.state.exists())

    def test_demo_marker_rejects_an_explicit_folder(self):
        self.config['exclude_markers'] = ['Demo/trailer.mp4']
        release = self.build()
        demo = self.root / 'Przeniesione wydanie'
        shutil.copytree(self.game, demo)
        (demo / 'Demo').mkdir()
        (demo / 'Demo/trailer.mp4').write_bytes(b'demo')
        self.check(self.play(release, demo, answers=f'{self.game}\n'))
        self.assertIn('wykluczony znacznik: Demo/trailer.mp4', self.last_log(release))
        self.assertFalse((demo / f'.{SLUG}-pl').exists())
        self.assertTrue((self.game / 'Data/new.txt').is_file())

    def test_other_game_version_no_or_enter_cancels_without_changes(self):
        release = self.build()
        (self.game / 'ToolboxTestGame.exe').write_bytes(b'exe v2')
        for answer in ('n\n', '\n', ''):
            with self.subTest(answer=answer):
                self.check(self.play(release, self.game, answers=answer), code=2)
                log = self.last_log(release)
                self.assertIn('różni się od wersji', log)
                self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')
                self.assertFalse(self.state.exists())

    def test_other_game_version_yes_installs_with_warning(self):
        release = self.build()
        (self.game / 'ToolboxTestGame.exe').write_bytes(b'exe v2')
        self.check(self.play(release, self.game, answers='Tak\n'))
        log = self.last_log(release)
        self.assertIn('zainstalowane, ale może nie działać', log)
        self.assertNotIn('zakończona sukcesem', log)
        self.assertEqual((self.game / 'Data/new.txt').read_bytes(), b'new file')

    def test_version_check_uses_backup_of_replaced_file(self):
        self.config['version_check'] = ['Data/tekst PL.txt']
        release = self.build()
        self.check(self.play(release, self.game))
        self.check(self.play(release, self.game))
        self.assertNotIn('różni się od wersji', self.last_log(release))

    def test_missing_payload_fails_before_changes(self):
        release = self.build()
        (release / 'GameFiles/Data/new.txt').unlink()
        self.check(self.play(release, self.game), code=1)
        self.assertIn('nie powiodła się', self.last_log(release))
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')
        self.assertFalse(self.state.exists())

    def test_uninstall_old_installer_state(self):
        release = self.build()
        (self.state / 'base/Data').mkdir(parents=True)
        (self.state / 'lock').mkdir()
        (self.state / 'base/Data/tekst PL.txt').write_bytes(b'EN original')
        (self.state / 'base.tsv').write_text('abc\tData/tekst PL.txt\n-\tData/new.txt\n', encoding='utf-8')
        (self.game / 'Data/tekst PL.txt').write_bytes(b'old PL')
        (self.game / 'Data/new.txt').write_bytes(b'old new')
        self.check(self.play(release, self.game, uninstall=True))
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')
        self.assertFalse((self.game / 'Data/new.txt').exists())
        self.assertFalse(self.state.exists())

    def test_uninstall_when_not_installed(self):
        release = self.build()
        self.check(self.play(release, self.game, uninstall=True))
        log = self.last_log(release)
        self.assertIn('Nic do odinstalowania', log)
        self.assertNotIn('Odinstalowanie zakończone', log)

    def test_uninstall_from_game_folder_after_package_was_deleted(self):
        release = self.build()
        self.check(self.play(release, self.game))
        shutil.rmtree(release)
        launcher = self.game / f'odinstaluj-spolszczenie-{SLUG}{self.LAUNCHER}'
        out = self.check(self.run_launcher(launcher))
        self.assertIn('Odinstalowanie zakończone pomyślnie', out)
        self.assertEqual((self.game / 'Data/tekst PL.txt').read_bytes(), b'EN original')
        self.assertFalse((self.game / 'Data/new.txt').exists())
        self.assertFalse(launcher.exists())
        self.assertFalse(self.state.exists())
        log = Path(re.search(r'Log: (.+)', out).group(1).strip())
        if not log.exists():  # Git Bash podaje ścieżkę MSYS; TMPDIR wskazuje self.root
            log = self.root / log.name
        self.assertIn('Odinstalowanie zakończone pomyślnie', log.read_text(encoding='utf-8-sig'))
        log.unlink()


@unittest.skipUnless(bash_usable(), 'Wymagany bash (Linux lub Git Bash)')
class BashInstallerTests(PlayerScenarios, Fixture):
    LAUNCHER = '.sh'

    def run_launcher(self, launcher):
        self.env['TMPDIR'] = str(self.root)  # log odinstalatora z gry trafia do katalogu tymczasowego
        return subprocess.run(['bash', str(launcher)], input='', capture_output=True, text=True,
                              encoding='utf-8', env=self.env, timeout=60)

    def play(self, release, game=None, uninstall=False, answers=''):
        command = ['bash', str(release / ('odinstaluj.sh' if uninstall else 'instaluj.sh'))]
        if game is not None:
            command += ['--game', str(game)]
        return subprocess.run(command, input=answers, capture_output=True, text=True,
                              encoding='utf-8', env=self.env, timeout=60)

    def test_steam_library_detection(self):
        release = self.build()
        library = self.home / 'SteamLibrary'
        steam = self.home / '.local/share/Steam/steamapps'
        steam.mkdir(parents=True)
        (steam / 'libraryfolders.vdf').write_text(
            '"libraryfolders"\n{\n "1"\n {\n  "path"  "' + str(library).replace('\\', '\\\\') + '"\n }\n}\n',
            encoding='utf-8')
        target = library / 'steamapps/common/Gra'
        shutil.copytree(self.game, target)
        self.check(self.play(release))
        self.assertEqual((target / 'Data/new.txt').read_bytes(), b'new file')

    def test_hidden_steam_folder_is_not_an_automatic_match(self):
        release = self.build()
        target = self.home / '.steam/steam/steamapps/common/.hidden'
        shutil.copytree(self.game, target)
        self.check(self.play(release), 2)
        self.assertFalse((target / 'Data/new.txt').exists())

    def test_uninstall_restores_hidden_file(self):
        self.config['files'].append('Data/.hidden')
        (self.payload / 'Data/.hidden').write_bytes(b'PL')
        (self.game / 'Data/.hidden').write_bytes(b'EN')
        release = self.build()
        self.check(self.play(release, self.game))
        self.check(self.play(release, self.game, uninstall=True))
        self.assertEqual((self.game / 'Data/.hidden').read_bytes(), b'EN')

    def test_multiple_games_numbered_choice(self):
        release = self.build()
        common = self.home / '.steam/steam/steamapps/common'
        for name in ('A', 'B'):
            shutil.copytree(self.game, common / name)
        out = self.check(self.play(release, answers='2\n'))
        self.assertIn('[2]', out)
        self.assertTrue((common / 'B/Data/new.txt').exists())
        self.assertFalse((common / 'A/Data/new.txt').exists())


@unittest.skipUnless(os.name == 'nt' and shutil.which('powershell'), 'Wymagany Windows PowerShell 5.1')
class PowerShellInstallerTests(PlayerScenarios, Fixture):
    LAUNCHER = '.bat'

    def run_launcher(self, launcher):
        result = subprocess.run(['cmd', '/c', str(launcher)], input=b'', capture_output=True,
                                env=self.env, timeout=120)
        result.stdout = result.stdout.decode('utf-8', 'replace')
        result.stderr = result.stderr.decode('utf-8', 'replace')
        return result

    def play(self, release, game=None, uninstall=False, answers=''):
        command = ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(release / 'instaluj.ps1')]
        if game is not None:
            command += ['-GamePath', str(game)]
        if uninstall:
            command.append('-Uninstall')
        # Wejście jako UTF-8 (skrypt przełącza InputEncoding przy przekierowaniu).
        result = subprocess.run(command, input=answers.encode('utf-8'), capture_output=True,
                                env=self.env, timeout=120)
        result.stdout = result.stdout.decode('utf-8', 'replace')
        result.stderr = result.stderr.decode('utf-8', 'replace')
        return result

    def test_bat_wrapper_keeps_exit_code(self):
        release = self.build()
        result = subprocess.run(['cmd', '/c', str(release / 'odinstaluj.bat'), '-GamePath', str(self.root / 'nie-ma')],
                                input='\n', capture_output=True, text=True, errors='replace',
                                env=self.env, timeout=120)
        self.assertEqual(result.returncode, 2, result.stdout)

    def test_bat_explains_how_to_extract_incomplete_package(self):
        release = self.build()
        for missing in ('GameFiles', 'instaluj.ps1'):
            with self.subTest(missing=missing):
                path = release / missing
                (shutil.rmtree if path.is_dir() else Path.unlink)(path)
                result = subprocess.run(['cmd', '/c', str(release / 'instaluj.bat')], input='',
                                        capture_output=True, text=True, errors='replace', env=self.env, timeout=30)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn('rozpakuj CALE archiwum ZIP', result.stdout)


if __name__ == '__main__':
    unittest.main()
