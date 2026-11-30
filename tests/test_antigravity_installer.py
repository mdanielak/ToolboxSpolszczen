"""Gemini Antigravity installation and configuration tests: synthetic projects, offline."""
from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('agy_installer', ROOT / 'tools/install_toolbox_agy.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob('*') if p.is_file()}


class AntigravityInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='agy-toolbox-')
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
        self.assertFalse((self.game / '.opencode').exists())
        self.assertFalse((self.game / '.codex').exists())
        self.assertTrue((self.game / '.agents/subagents.json').is_file())
        self.assertTrue((self.game / '.agents/workflow.md').is_file())
        for name in ('spolszcz', 'spolszcz-kontynuuj', 'spolszcz-review', 'spolszcz-lekcje',
                     'deprecated-spolszcz-header-jpg', 'spolszcz-migruj-bepinex'):
            self.assertTrue((self.game / f'.agents/skills/{name}/SKILL.md').is_file())

    def test_existing_instructions_codex_and_opencode_survive(self):
        agents = self.game / 'AGENTS.md'
        agents.write_text('Moje instrukcje\n', encoding='utf-8')
        legacy = self.game / '.opencode/notes.txt'
        legacy.parent.mkdir()
        legacy.write_bytes(b'legacy')
        codex_cfg = self.game / '.codex/config.toml'
        codex_cfg.parent.mkdir()
        codex_cfg.write_bytes(b'model = "gpt-6-sol"\n')
        self.install()
        self.install(update=True)
        self.assertTrue(agents.read_text(encoding='utf-8').startswith('Moje instrukcje\n'))
        self.assertEqual(agents.read_text(encoding='utf-8').count(installer.START), 1)
        self.assertEqual(legacy.read_bytes(), b'legacy')
        self.assertEqual(codex_cfg.read_bytes(), b'model = "gpt-6-sol"\n')

    def test_windows_wrapper_and_error_exit_code(self):
        powershell = shutil.which('powershell') or shutil.which('pwsh')
        if not powershell:
            self.skipTest('PowerShell unavailable')
        command = [powershell, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                   str(ROOT / 'instaluj-toolbox.ps1'), '--agy', '--projekt']
        environment = dict(os.environ, PYTHONUTF8='1')
        good = subprocess.run([*command, str(self.game)], capture_output=True,
                              encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        bad = subprocess.run([*command, str(self.base / 'missing')], capture_output=True,
                             encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertNotEqual(bad.returncode, 0)


class AntigravityConfigurationTests(unittest.TestCase):
    def test_subagents_models_and_single_writer_policy(self):
        cfg = json.loads((ROOT / 'providers/antigravity/subagents.json').read_text(encoding='utf-8'))
        self.assertEqual(cfg['platform'], 'gemini-antigravity')
        self.assertEqual(cfg['max_concurrent_writers'], 1)
        self.assertIn('research', cfg['builtin_subagents'])
        self.assertFalse(cfg['builtin_subagents']['research']['AllowWrites'])
        self.assertIn('image-generator', cfg['builtin_subagents'])
        expected_models = {
            'translator': 'inherit',
            'fonts': 'pro',
            'expert': 'pro',
            'reviewer': 'inherit',
            'helper': 'flash',
        }
        for name, model in expected_models.items():
            role = cfg['subagents'][name]
            self.assertEqual(role['Name'], name)
            self.assertEqual(role['Model'], model)
            self.assertEqual(role['Workspace'], 'inherit')
            self.assertTrue(role['EnableWriteTools'])
            self.assertFalse(role['EnableSubagentTools'])
            self.assertFalse(role['EnableMCPTools'])
            self.assertTrue(role['SystemPrompt'])

    def test_fonts_uses_pro_and_no_unsupported_effort_keys(self):
        cfg = json.loads((ROOT / 'providers/antigravity/subagents.json').read_text(encoding='utf-8'))
        self.assertEqual(cfg['subagents']['fonts']['Model'], 'pro')
        self.assertIn('FontPL', cfg['subagents']['fonts']['SystemPrompt'])
        for name, role in cfg['subagents'].items():
            self.assertNotIn('Effort', role, name)

    def test_workflow_contains_token_optimizations_and_native_tools(self):
        workflow = (ROOT / 'providers/antigravity/workflow.md').read_text(encoding='utf-8')
        for marker in ('define_subagent', 'invoke_subagent', 'send_message',
                       'ask_question', 'research', 'image-generator',
                       'Progressive Disclosure', '.agents/TOOLBOXSPOLSZCZEN.txt'):
            self.assertIn(marker, workflow)

    def test_providers_directory_is_single_source_of_truth(self):
        expected = (
            'providers/antigravity/AGENTS.md',
            'providers/antigravity/subagents.json',
            'providers/antigravity/workflow.md',
            'providers/codex/AGENTS.md',
            'providers/codex/config.toml',
            'providers/codex/workflow.md',
            'providers/codex/agents/translator.toml',
            'providers/codex/agents/fonts.toml',
            'providers/codex/agents/reviewer.toml',
            'providers/codex/agents/helper.toml',
            'providers/claude/CLAUDE.md',
            'providers/claude/workflow.md',
            'providers/claude/agents/translator.md',
            'providers/claude/agents/fonts.md',
            'providers/claude/agents/expert.md',
            'providers/claude/agents/reviewer.md',
            'providers/claude/agents/helper.md',
        )
        for rel in expected:
            self.assertTrue((ROOT / rel).is_file(), rel)
        for duplicate in ('.codex', '.agents/workflow.md', '.agents/subagents.json', 'tools/sync_providers.py'):
            self.assertFalse((ROOT / duplicate).exists(), duplicate)


if __name__ == '__main__':
    unittest.main()
