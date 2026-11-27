"""Claude Code installation and configuration tests: synthetic projects, offline."""
from contextlib import redirect_stdout
import importlib.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('claude_installer', ROOT / 'tools/install_toolbox_claude.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
START = '<!-- ToolboxSpolszczen: begin -->'


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob('*') if p.is_file()}


class ClaudeInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='claude-toolbox-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.game = self.base / 'Gra żółć [PL] ze spacjami'
        self.game.mkdir()

    def install(self, **kwargs):
        with redirect_stdout(io.StringIO()):
            return installer.install(self.game, **kwargs)

    def test_install_and_repeat_are_idempotent(self):
        self.install()
        first = snapshot(self.game)
        result = self.install()
        self.assertEqual(result['changed'], 0)
        self.assertEqual(first, snapshot(self.game))
        self.assertEqual((self.game / installer.POINTER).read_text(encoding='utf-8').strip(), str(ROOT))
        self.assertTrue((self.game / '.claude/workflow.md').is_file())
        for role in installer.REQUIRED_ROLES:
            self.assertTrue((self.game / f'.claude/agents/{role}.md').is_file())
        for name in ('spolszcz', 'spolszcz-kontynuuj', 'spolszcz-review', 'ocen-spolszczenie-smart',
                     'fontpl-v2', 'deprecated-fontpl', 'translate'):
            self.assertTrue((self.game / f'.claude/skills/{name}/SKILL.md').is_file())
        # Claude Code nie czyta .agents/ - skille i role mają być tylko w .claude/
        self.assertFalse((self.game / '.agents').exists())
        self.assertFalse((self.game / 'AGENTS.md').exists())

    def test_own_claude_md_and_other_providers_survive(self):
        claude_md = self.game / 'CLAUDE.md'
        claude_md.write_text('Moje instrukcje\n', encoding='utf-8')
        agents = self.game / 'AGENTS.md'
        agents.write_text('Instrukcje Codex\n', encoding='utf-8')
        codex_cfg = self.game / '.codex/config.toml'
        codex_cfg.parent.mkdir()
        codex_cfg.write_bytes(b'model = "gpt-6-sol"\n')
        self.install()
        self.install(update=True)
        text = claude_md.read_text(encoding='utf-8')
        self.assertTrue(text.startswith('Moje instrukcje\n'))
        self.assertEqual(text.count(START), 1)
        self.assertIn('/ocen-spolszczenie-smart', text)
        self.assertEqual(agents.read_text(encoding='utf-8'), 'Instrukcje Codex\n')
        self.assertEqual(codex_cfg.read_bytes(), b'model = "gpt-6-sol"\n')

    def test_update_backs_up_tools_but_preserves_engine_notes_and_custom_skills(self):
        self.install()
        tool = self.game / '.claude/skills/spolszcz-review/templates/review_tools.py'
        tool.write_bytes(b'local tool')
        note = self.game / '.claude/skills/game-recon/references/engines/unity.md'
        note.write_bytes(b'local experience')
        custom = self.game / '.claude/skills/custom/SKILL.md'
        custom.parent.mkdir()
        custom.write_bytes(b'custom')
        result = self.install(update=True)
        self.assertEqual((result['backup'] / tool.relative_to(self.game)).read_bytes(), b'local tool')
        source = ROOT / '.agents/skills/spolszcz-review/templates/review_tools.py'
        self.assertEqual(tool.read_bytes(), source.read_bytes())
        self.assertEqual(note.read_bytes(), b'local experience')
        self.assertEqual(custom.read_bytes(), b'custom')

    def test_foreign_workflow_is_not_overwritten(self):
        workflow = self.game / '.claude/workflow.md'
        workflow.parent.mkdir()
        workflow.write_text('moj proces\n', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(workflow.read_text(encoding='utf-8'), 'moj proces\n')

    def test_broken_role_definition_is_refused_before_any_write(self):
        source = self.base / 'toolbox'
        shutil.copytree(ROOT / '.agents/skills', source / '.agents/skills',
                        ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT / 'providers/claude', source / 'providers/claude')
        role = source / 'providers/claude/agents/fonts.md'
        role.write_text(role.read_text(encoding='utf-8').replace('effort: medium\n', ''), encoding='utf-8')
        with self.assertRaises(ValueError):
            self.install(source=source)
        self.assertEqual(list(self.game.iterdir()), [])

    def test_shell_wrapper(self):
        command = ['sh', str(ROOT / 'instaluj-toolbox.sh'), '--claude', '--projekt']
        environment = dict(os.environ, PYTHONUTF8='1')
        good = subprocess.run([*command, str(self.game)], capture_output=True,
                              encoding='utf-8', errors='replace', env=environment, timeout=60)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        bad = subprocess.run([*command, str(self.base / 'missing')], capture_output=True,
                             encoding='utf-8', errors='replace', env=environment, timeout=60)
        self.assertNotEqual(bad.returncode, 0)


class ClaudeConfigurationTests(unittest.TestCase):
    def test_roles_models_and_efforts(self):
        expected = {'translator': ('opus', 'medium'), 'fonts': ('opus', 'medium'),
                    'expert': ('opus', 'high'), 'reviewer': ('sonnet', 'medium'),
                    'helper': ('haiku', 'low')}
        for name, (model, effort) in expected.items():
            data = (ROOT / f'providers/claude/agents/{name}.md').read_bytes()
            fields = installer.validate_agent(name, data)
            self.assertEqual((fields['model'], fields['effort']), (model, effort))
            text = data.decode('utf-8')
            self.assertNotIn('.agents/workflow.md', text)
            for foreign in ('Gemini', 'Hydrogen', 'Argon', 'conversationId', 'ask_question'):
                self.assertNotIn(foreign, text)

    def test_workflow_uses_claude_code_tools(self):
        workflow = (ROOT / 'providers/claude/workflow.md').read_text(encoding='utf-8')
        for marker in ('AskUserQuestion', 'SendMessage', '`Agent`', 'ocen-spolszczenie-smart',
                       '.claude/TOOLBOXSPOLSZCZEN.txt', 'sam napisz, skompiluj i przetestuj plugin',
                       'instalator kopiujący'):
            self.assertIn(marker, ' '.join(workflow.split()))
        for foreign in ('ask_question', 'invoke_subagent', 'conversationId', 'Hydrogen'):
            self.assertNotIn(foreign, workflow)


class EvaluationSkillTests(unittest.TestCase):
    def test_final_evaluation_skill_is_wired_into_every_workflow(self):
        skill = (ROOT / '.agents/skills/ocen-spolszczenie-smart/SKILL.md').read_text(encoding='utf-8')
        for marker in ('docs/REVIEW-RRRR-MM-DD.md', 'Jakość tłumaczenia', 'Wierność', 'Klimat',
                       'Technikalia', '1–10'):
            self.assertIn(marker, skill)
        self.assertTrue((ROOT / '.agents/skills/ocen-spolszczenie-smart/templates/REVIEW-ocena.md').is_file())
        for workflow in ('providers/antigravity/workflow.md', 'providers/codex/workflow.md', 'providers/claude/workflow.md'):
            text = (ROOT / workflow).read_text(encoding='utf-8')
            # ocena jest ostatnim etapem w linii etapów procesu
            self.assertRegex(' '.join(text.split()), r'spolszcz-lekcje`? → `?ocen-spolszczenie-smart', workflow)


if __name__ == '__main__':
    unittest.main()
