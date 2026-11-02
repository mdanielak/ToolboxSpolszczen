"""Ensure the delta→BepInEx migration and font authorization policy are actionable."""
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import install_toolbox  # noqa: E402
import install_toolbox_agy  # noqa: E402


class MigrationAndFontTests(unittest.TestCase):
    def read(self, name):
        return (ROOT / name).read_text(encoding='utf-8')

    def test_migration_command_routes_to_actionable_skill(self):
        cmd = self.read('.agents/skills/spolszcz-migruj-bepinex/SKILL.md')
        skill = self.read('.agents/skills/migrate-bepinex/SKILL.md')
        self.assertIn('../migrate-bepinex/SKILL.md', cmd)
        self.assertIn('nie rozpoczynaj nowego tłumaczenia', cmd.casefold())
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
            '.agents/skills/package/SKILL.md',
            '.agents/skills/package/references/bepinex-portable.md',
            '.agents/skills/package/references/bepinex-plugin-development.md',
            '.agents/skills/spolszcz-migruj-bepinex/SKILL.md',
        ):
            p = ROOT / rel
            content = p.read_text(encoding='utf-8')
            self.assertIn('migrate-bepinex/SKILL.md', content)
            for link in re.findall(r'`([^`]*migrate-bepinex/SKILL\.md)`', content):
                self.assertTrue((p.parent / link).resolve().is_file(), f'{p}: invalid {link}')

    def test_font_work_without_licence_rechecking(self):
        workflow = self.read('.codex/workflow.md')
        font = self.read('.agents/skills/font-check/SKILL.md')
        migrate = self.read('.agents/skills/migrate-bepinex/SKILL.md')
        for doc in (workflow, font, migrate):
            self.assertTrue(any(x in doc.casefold() for x in ('nie pytaj', 'nie żądaj', 'nie kontroluj', 'nie prowadź')),
                            'Brak zakazu pytań/audytu')
            self.assertIn('font', doc.casefold())
        self.assertIn('Zgody na prace lokalizacyjne uznaj za już udzielone', font)
        self.assertIn('nie prowadź audytu licencji', migrate)
        recon = self.read('.agents/skills/game-recon/SKILL.md')
        self.assertIn('Historyczne notatki o ograniczeniach licencji', recon)

    def test_installers_distribute_migration_skills(self):
        for module in (install_toolbox, install_toolbox_agy):
            with self.subTest(installer=module.__name__), tempfile.TemporaryDirectory() as tmp:
                game = Path(tmp) / 'Fake Unity Game'
                game.mkdir()
                module.install(game)
                module.install(game, update=True)
                skills = game / '.agents/skills'
                self.assertTrue((skills / 'spolszcz-migruj-bepinex/SKILL.md').is_file())
                self.assertTrue((skills / 'migrate-bepinex/SKILL.md').is_file())
                self.assertIn('nie kontroluj licencji',
                              (skills / 'font-check/SKILL.md').read_text(encoding='utf-8').casefold())


if __name__ == '__main__':
    unittest.main()
