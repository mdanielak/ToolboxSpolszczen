"""INSTALUJ-TOOLBOX-ALL i AKTUALIZUJ-WSZYSTKIE-GRY na sztucznych projektach, offline."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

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

    def tool(self, *args):
        env = dict(os.environ, HOME=str(self.base / 'home'), PYTHONDONTWRITEBYTECODE='1')
        env.pop('ProgramFiles(x86)', None)
        env.pop('ProgramFiles', None)
        return subprocess.run([sys.executable, '-B', str(SCRIPT), *args], capture_output=True, text=True,
                              env=env, check=False)

    def game(self, name):
        path = self.games / name
        path.mkdir()
        return path

    def test_install_all_three_and_update(self):
        game = self.game('Gra żółć')
        result = self.tool('--projekt', str(game))
        self.assertEqual(result.returncode, 0, result.stderr)
        for directory in MANIFESTS:
            self.assertTrue((game / directory / 'toolbox-manifest.json').is_file(), directory)
        self.assertTrue((game / '.claude/skills/spolszcz/SKILL.md').is_file())
        self.assertTrue((game / '.agents/skills/spolszcz/SKILL.md').is_file())
        again = self.tool('--projekt', str(game), '--aktualizuj')
        self.assertEqual(again.returncode, 0, again.stderr)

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
        self.tool('--projekt', str(game))
        link = self.base / 'link'
        link.symlink_to(self.games, target_is_directory=True)
        result = self.tool('--wszystkie-gry', '--katalog', str(link))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f'OK   Gra  [{", ".join(MANIFESTS.values())}]', result.stdout)

    def test_no_games_found(self):
        result = self.tool('--wszystkie-gry', '--katalog', str(self.games))
        self.assertEqual(result.returncode, 1)
        self.assertIn('Nie znaleziono', result.stdout)

    def test_wrappers_exist_and_call_module(self):
        for name, flag in (('INSTALUJ-TOOLBOX-ALL', ''), ('AKTUALIZUJ-WSZYSTKIE-GRY', '--wszystkie-gry')):
            for ext in ('.sh', '.ps1'):
                text = (ROOT / (name + ext)).read_text(encoding='utf-8')
                self.assertIn('tools/install_toolbox_all.py', text)
                if flag:
                    self.assertIn(flag, text)
            self.assertTrue(os.access(ROOT / (name + '.sh'), os.X_OK))


if __name__ == '__main__':
    unittest.main()
