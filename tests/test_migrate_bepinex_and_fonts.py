"""Ensure the delta→BepInEx migration and font authorization policy are actionable."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class MigrationAndFontTests(unittest.TestCase):
    def read(self, name):
        return (ROOT / name).read_text(encoding='utf-8')

    def test_migration_command_routes_to_actionable_skill(self):
        cmd = self.read('.opencode/commands/spolszcz-migruj-bepinex.md')
        skill = self.read('.opencode/skills/migrate-bepinex/SKILL.md')
        self.assertIn('agent: localizer', cmd)
        self.assertIn('migrate-bepinex', cmd)
        for marker in (
            'nie rozpoczynaj nowego tłumaczenia',
            'czystych plikach oryginalnej gry',
            'Harmony',
            'przenieś uprzednio zaakceptowany atlas',
            'test w grze: niewykonany',
            'Nie kładź nowego ZIP-a',
            'Starej paczki delta nie kasuj',
        ):
            self.assertIn(marker.casefold(), skill.casefold())

    def test_links_instructions_are_connected(self):
        for rel in (
            '.opencode/skills/package/SKILL.md',
            '.opencode/skills/package/references/bepinex-portable.md',
            '.opencode/skills/package/references/bepinex-plugin-development.md',
        ):
            p = ROOT / rel
            content = p.read_text(encoding='utf-8')
            self.assertIn('migrate-bepinex/SKILL.md', content)
            import re
            for link in re.findall(r'`([^`]*migrate-bepinex/SKILL\.md)`',content):
                self.assertTrue((p.parent/link).resolve().is_file(), f'{p}: invalid {link}')

    def test_font_work_without_licence_rechecking(self):
        loc = self.read('.opencode/agents/localizer.md')
        font = self.read('.opencode/skills/font-check/SKILL.md')
        migrate = self.read('.opencode/skills/migrate-bepinex/SKILL.md')
        for doc in (loc,font,migrate):
            self.assertTrue(any(x in doc.casefold() for x in ('nie pytaj', 'nie żądaj', 'nie kontroluj', 'nie prowadź audytu')), 'Brak zakazu pytań/audytu')
            self.assertIn('font', doc.casefold())
        self.assertIn('Zgody na prace lokalizacyjne uznaj za już udzielone',font)
        self.assertIn('Akceptacja **wyglądu i działania**',loc)
        self.assertIn('nie prowadź audytu licencji',migrate)
        recon = self.read('.opencode/skills/game-recon/SKILL.md')
        self.assertIn('Historyczne notatki o ograniczeniach licencji', recon)

    def test_installer_distributes_new_command_and_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)/'Fake Unity Game'
            game.mkdir()
            installer = ROOT/'INSTALUJ-TOOLBOX.sh'
            for args in ([],['--aktualizuj']):
                proc = subprocess.run(['sh',str(installer),'--projekt',str(game),*args],
                    capture_output=True,text=True,timeout=20)
                self.assertEqual(proc.returncode,0,(proc.stdout,proc.stderr))
            self.assertTrue((game/'.opencode/commands/spolszcz-migruj-bepinex.md').is_file())
            self.assertTrue((game/'.opencode/skills/migrate-bepinex/SKILL.md').is_file())
            self.assertIn('nie kontroluj licencji', (game/'.opencode/skills/font-check/SKILL.md').read_text(encoding='utf-8').casefold())

if __name__ == '__main__':
    unittest.main()
