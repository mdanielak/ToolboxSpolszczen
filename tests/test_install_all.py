"""instaluj-toolbox (--agy/--codex/--claude/--all/--wszystkie-gry) na sztucznych projektach, offline."""
import importlib.util
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'tools/install_toolbox_all.py'
MANIFESTS = {'.agents': 'Antigravity', '.codex': 'Codex', '.claude': 'Claude Code'}


class InstallAllTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='toolbox-all-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.games = self.base / 'Gry ze spacjami'
        self.games.mkdir()

        # Bezpiecznik: zanim jakikolwiek test uruchomi --wszystkie-gry bez --podglad, sprawdź
        # w trybie tylko do odczytu, że narzędzie nie widzi żadnej prawdziwej gry autora.
        probe = self.base / 'pusty'
        probe.mkdir()
        preview = self.tool('--wszystkie-gry', '--katalog', str(probe), '--podglad')
        if 'Nie znaleziono' not in preview.stdout:
            self.fail('Izolacja Steama nie działa, test widzi prawdziwe gry:\n' + preview.stdout)

    def tool(self, *args):
        # Pusta lista korzeni Steama zamiast zgadywania zmiennych środowiska: na Windows klucze
        # środowiska są wielkimi literami (PROGRAMFILES), a Path.home() czyta USERPROFILE, nie HOME.
        env = dict(os.environ, HOME=str(self.base / 'home'), USERPROFILE=str(self.base / 'home'),
                   TOOLBOX_STEAM_ROOTS='', PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8')
        return subprocess.run([sys.executable, '-B', str(SCRIPT), *args], capture_output=True, text=True,
                              encoding='utf-8', env=env, check=False)

    def game(self, name):
        path = self.games / name
        path.mkdir()
        return path

    def test_install_all_three_and_noop_update_creates_no_backups(self):
        game = self.game('Gra żółć')
        result = self.tool('--all', '--projekt', str(game))
        self.assertEqual(result.returncode, 0, result.stderr)
        for directory in MANIFESTS:
            self.assertTrue((game / directory / 'toolbox-manifest.json').is_file(), directory)
        self.assertTrue((game / '.claude/skills/spolszcz/SKILL.md').is_file())
        self.assertTrue((game / '.agents/skills/spolszcz/SKILL.md').is_file())

        agents_md = (game / 'AGENTS.md').read_text(encoding='utf-8')
        self.assertIn('<!-- ToolboxSpolszczen:antigravity:begin -->', agents_md)
        self.assertIn('<!-- ToolboxSpolszczen:antigravity:end -->', agents_md)
        self.assertIn('<!-- ToolboxSpolszczen:codex:begin -->', agents_md)
        self.assertIn('<!-- ToolboxSpolszczen:codex:end -->', agents_md)
        self.assertIn('# ToolboxSpolszczen — Gemini Antigravity', agents_md)
        self.assertIn('# ToolboxSpolszczen — Codex CLI', agents_md)
        backups_after_install = set(game.rglob('toolbox-backup-*'))

        again = self.tool('--all', '--projekt', str(game), '--aktualizuj')
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertNotIn('Zmieniono: 1', again.stdout)
        self.assertEqual(set(game.rglob('toolbox-backup-*')), backups_after_install)

        all_games = self.tool('--wszystkie-gry', '--katalog', str(self.games))
        self.assertEqual(all_games.returncode, 0, all_games.stdout + all_games.stderr)
        self.assertIn('zmienionych plików: 0', all_games.stdout)
        self.assertEqual(set(game.rglob('toolbox-backup-*')), backups_after_install)

    def test_all_games_reports_preserved_local_engine_note(self):
        game = self.game('Gra z lekcją')
        self.assertEqual(self.tool('--claude', '--projekt', str(game)).returncode, 0)
        note = game / '.claude/skills/game-recon/references/engines/unity.md'
        note.write_bytes(b'lokalna lekcja')
        result = self.tool('--wszystkie-gry', '--katalog', str(self.games))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('zachowano lokalne (bez aktualizacji):', result.stdout)
        self.assertIn('unity.md', result.stdout)
        self.assertEqual(note.read_bytes(), b'lokalna lekcja')

    def test_legacy_agents_md_block_migrates_without_clobbering_other_provider(self):
        game = self.game('Gra legacy')
        self.assertEqual(self.tool('--all', '--projekt', str(game)).returncode, 0)
        # Symulacja starszej instalacji ALL: w AGENTS.md został tylko ogólny blok Codexa.
        codex_only = (ROOT / 'providers/codex/AGENTS.md').read_text(encoding='utf-8').strip()
        (game / 'AGENTS.md').write_text(
            f'Moje notatki\n\n<!-- ToolboxSpolszczen: begin -->\n{codex_only}\n<!-- ToolboxSpolszczen: end -->\n',
            encoding='utf-8',
        )

        migrated = self.tool('--wszystkie-gry', '--katalog', str(self.games))
        self.assertEqual(migrated.returncode, 0, migrated.stdout + migrated.stderr)
        agents_md = (game / 'AGENTS.md').read_text(encoding='utf-8')
        self.assertTrue(agents_md.startswith('Moje notatki\n'))
        self.assertNotIn('<!-- ToolboxSpolszczen: begin -->', agents_md)
        self.assertIn('<!-- ToolboxSpolszczen:antigravity:begin -->', agents_md)
        self.assertIn('<!-- ToolboxSpolszczen:codex:begin -->', agents_md)

        second = self.tool('--wszystkie-gry', '--katalog', str(self.games))
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn('zmienionych plików: 0', second.stdout)

    def test_provider_flag_selection_and_validation(self):
        game_agy = self.game('Tylko AGY')
        self.assertEqual(self.tool('--agy', '--projekt', str(game_agy)).returncode, 0)
        self.assertTrue((game_agy / '.agents/toolbox-manifest.json').is_file())
        self.assertFalse((game_agy / '.codex').exists())
        self.assertFalse((game_agy / '.claude').exists())

        game_combo = self.game('AGY i Claude')
        self.assertEqual(self.tool('--agy', '--claude', '--projekt', str(game_combo)).returncode, 0)
        self.assertTrue((game_combo / '.agents/toolbox-manifest.json').is_file())
        self.assertTrue((game_combo / '.claude/toolbox-manifest.json').is_file())
        self.assertFalse((game_combo / '.codex').exists())

        missing_flag = self.tool('--projekt', str(self.game('Bez flagi')))
        self.assertNotEqual(missing_flag.returncode, 0)
        self.assertIn('Wybierz providera', missing_flag.stderr)

        conflict = self.tool('--wszystkie-gry', '--agy', '--katalog', str(self.games))
        self.assertNotEqual(conflict.returncode, 0)

    def test_update_all_games_touches_only_installed_providers(self):
        codex_only = self.game('Tylko Codex')
        plain = self.game('Bez toolboxa')
        self.assertEqual(subprocess.run([sys.executable, '-B', str(ROOT / 'tools/install_toolbox.py'),
                                         '--projekt', str(codex_only)], capture_output=True).returncode, 0)
        skill = codex_only / '.agents/skills/spolszcz/SKILL.md'
        skill.write_text('stara wersja', encoding='utf-8')
        preview = self.tool('--wszystkie-gry', '--katalog', str(self.games), '--podglad')
        self.assertIn('Tylko Codex  [Codex]', preview.stdout)
        self.assertNotIn('Bez toolboxa', preview.stdout)
        self.assertEqual(skill.read_text(encoding='utf-8'), 'stara wersja')
        result = self.tool('--wszystkie-gry', '--katalog', str(self.games))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('Gier: 1, z błędem: 0', result.stdout)
        self.assertNotEqual(skill.read_text(encoding='utf-8'), 'stara wersja')
        self.assertFalse((codex_only / '.claude').exists())
        self.assertFalse((codex_only / '.agents/toolbox-manifest.json').exists())
        self.assertEqual(list(plain.iterdir()), [])

    def test_update_all_games_resolves_symlinked_library(self):
        game = self.game('Gra')
        self.tool('--all', '--projekt', str(game))
        link = self.base / 'link'
        try:
            link.symlink_to(self.games, target_is_directory=True)
        except OSError as error:  # Windows bez trybu dewelopera: brak uprawnień do dowiązań
            self.skipTest(f'Dowiązania symboliczne niedostępne: {error}')
        result = self.tool('--wszystkie-gry', '--katalog', str(link))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f'OK   Gra  [{", ".join(MANIFESTS.values())}]', result.stdout)

    def test_game_directory_flag_and_legacy_alias(self):
        for flag in ('--katalog-gry', '--projekt'):
            with self.subTest(flag=flag):
                game = self.game(f'Gra {flag}')
                result = self.tool('--codex', flag, str(game))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue((game / '.codex/toolbox-manifest.json').is_file())

    def test_steam_roots_are_explicit_and_env_override_is_honoured(self):
        spec = importlib.util.spec_from_file_location('install_toolbox_all', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        root = self.base / 'steam'
        (root / 'steamapps').mkdir(parents=True)
        extra = self.base / 'Biblioteka'
        vdf_path = str(extra).replace('\\', '\\\\')  # Steam zapisuje ukośniki odwrotne podwojone
        (root / 'steamapps/libraryfolders.vdf').write_text(f'"0" {{ "path" "{vdf_path}" }}', encoding='utf-8')
        self.assertEqual(module.steam_libraries([root]),
                         [root / 'steamapps/common', extra / 'steamapps/common'])
        self.assertEqual(module.steam_libraries([]), [])
        with mock.patch.dict(os.environ, {module.STEAM_ROOTS_ENV: ''}):
            self.assertEqual(module.default_steam_roots(), [])

    def test_linux_steam_roots_match_player_installer(self):
        spec = importlib.util.spec_from_file_location('install_toolbox_all', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        template = (ROOT / '.agents/skills/package/templates/copy-installer/instaluj.sh.in').read_text(encoding='utf-8')
        loop = template[template.index('for root in "$HOME/'):]
        loop = loop[:loop.index('; do')]
        self.assertEqual(tuple(re.findall(r'"\$HOME/([^"]+)"', loop)), module.LINUX_STEAM_ROOTS)

    def test_no_games_found(self):
        result = self.tool('--wszystkie-gry', '--katalog', str(self.games))
        self.assertEqual(result.returncode, 1)
        self.assertIn('Nie znaleziono', result.stdout)

    def test_wrappers_exist_and_work_from_outside_repo(self):
        for ext in ('.sh', '.ps1'):
            text = (ROOT / ('instaluj-toolbox' + ext)).read_text(encoding='utf-8')
            self.assertIn('tools/install_toolbox_all.py', text)
        self.assertTrue(os.access(ROOT / 'instaluj-toolbox.sh', os.X_OK))
        for flag, manifest in (('--agy', '.agents/toolbox-manifest.json'),
                               ('--codex', '.codex/toolbox-manifest.json'),
                               ('--claude', '.claude/toolbox-manifest.json')):
            game = self.game(f'Wrapper {flag}')
            res = subprocess.run(['sh', str(ROOT / 'instaluj-toolbox.sh'), flag, '--projekt', str(game)],
                                 cwd=self.base, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((game / manifest).is_file())


if __name__ == '__main__':
    unittest.main()
