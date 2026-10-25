"""Prevent the packaging workflow from outsourcing plugin/delta coding to the user."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WorkflowInstructionsTests(unittest.TestCase):
    def test_unity_coding_workflow_is_mandatory_and_connected(self):
        package = (ROOT / '.opencode/skills/package/SKILL.md').read_text()
        localizer = (ROOT / '.opencode/agents/localizer.md').read_text()
        bepinex = (ROOT / '.opencode/skills/package/references/bepinex-portable.md').read_text()
        developer = (ROOT / '.opencode/skills/package/references/bepinex-plugin-development.md').read_text()
        self.assertIn('bepinex-plugin-development.md', package)
        self.assertIn('bepinex-plugin-development.md', bepinex)
        self.assertIn('samodzielnie napisz, skompiluj i przetestuj plugin', localizer)
        self.assertIn('projektem `.csproj`', developer)
        self.assertIn('Skompiluj kod sam', developer)
        self.assertIn('Dopiero po kompilacji', developer)

    def test_delta_programming_belongs_to_agent(self):
        package = (ROOT / '.opencode/skills/package/SKILL.md').read_text()
        deltas = (ROOT / '.opencode/skills/package/references/deltas.md').read_text()
        self.assertIn('instalator delta jako domyślna metoda', package)
        self.assertIn('napisz generator patchy oraz instalator', deltas)


if __name__ == '__main__':
    unittest.main()
