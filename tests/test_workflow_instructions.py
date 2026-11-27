"""Prevent the packaging workflow from outsourcing plugin/delta coding to the user."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ('providers/antigravity/workflow.md', 'providers/codex/workflow.md', 'providers/claude/workflow.md')


def read(relative):
    return (ROOT / relative).read_text(encoding='utf-8')


def flat(text):
    return ' '.join(text.split())


class WorkflowInstructionsTests(unittest.TestCase):
    def test_unity_coding_workflow_is_mandatory_and_connected(self):
        package = read('.agents/skills/package/SKILL.md')
        bepinex = read('.agents/skills/package/references/bepinex-portable.md')
        developer = read('.agents/skills/package/references/bepinex-plugin-development.md')
        self.assertIn('bepinex-plugin-development.md', package)
        self.assertIn('bepinex-plugin-development.md', bepinex)
        for workflow in WORKFLOWS:
            with self.subTest(workflow=workflow):
                self.assertIn('sam napisz, skompiluj i przetestuj plugin', flat(read(workflow)))
        self.assertIn('projektem `.csproj`', developer)
        self.assertIn('Skompiluj kod sam', developer)
        self.assertIn('Dopiero po kompilacji', developer)

    def test_copy_installer_is_default_and_delta_exceptional(self):
        package = read('.agents/skills/package/SKILL.md')
        deltas = read('.agents/skills/package/references/deltas.md')
        contract = read('.agents/skills/package/references/installer-contract.md')
        self.assertIn('instalator kopiujący jako domyślna metoda', package)
        self.assertIn('Delta tylko wyjątkowo', package)
        self.assertIn('napisz generator patchy', flat(deltas))
        self.assertIn('[T/n]', contract)
        self.assertIn('maks. 3', contract)
        for workflow in WORKFLOWS:
            with self.subTest(workflow=workflow):
                content = flat(read(workflow))
                self.assertIn('instalator kopiujący', content)
                self.assertNotIn('game-header-pl', content)
                self.assertNotIn('→ `deprecated-spolszcz-header-jpg`', content)
                self.assertNotIn('→ deprecated-spolszcz-header-jpg', content)

    def test_readme_templates_have_no_jargon(self):
        for name in ('CZYTAJ_MNIE.txt',):
            text = read(f'.agents/skills/package/templates/{name}')
            with self.subTest(template=name):
                for jargon in ('zastany', 'snapshot', 'operacji', 'ratunkow', 'przt'):
                    self.assertNotIn(jargon, text)
                self.assertIn('ODINSTALOWANIE', text)


if __name__ == '__main__':
    unittest.main()
