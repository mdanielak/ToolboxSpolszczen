"""Codex installation: synthetic projects, no model calls or user config writes."""
from contextlib import redirect_stdout
import importlib.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('codex_installer', ROOT / 'tools/install_toolbox.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob('*') if p.is_file()}


class CodexInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='codex-toolbox-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.game = self.base / 'Gra żółć [PL] ze spacjami'
        self.game.mkdir()

    def install(self, **kwargs):
        with redirect_stdout(io.StringIO()):
            return installer.install(self.game, **kwargs)

    def test_existing_instructions_and_opencode_survive(self):
        agents = self.game / 'AGENTS.md'
        agents.write_text('Moje instrukcje\n', encoding='utf-8')
        legacy = self.game / '.opencode/notes.txt'
        legacy.parent.mkdir()
        legacy.write_bytes(b'legacy')
        self.install()
        self.install(update=True)
        self.assertTrue(agents.read_text(encoding='utf-8').startswith('Moje instrukcje\n'))
        self.assertEqual(agents.read_text(encoding='utf-8').count(installer.START), 1)
        self.assertEqual(legacy.read_bytes(), b'legacy')

    def test_windows_wrapper_and_error_exit_code(self):
        powershell = shutil.which('powershell') or shutil.which('pwsh')
        if not powershell:
            self.skipTest('PowerShell unavailable')
        command = [powershell, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                   str(ROOT / 'instaluj-toolbox.ps1'), '--codex', '--projekt']
        environment = dict(os.environ, PYTHONUTF8='1')
        good = subprocess.run([*command, str(self.game)], capture_output=True,
                              encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        bad = subprocess.run([*command, str(self.base / 'missing')], capture_output=True,
                             encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertNotEqual(bad.returncode, 0)


class CodexConfigurationTests(unittest.TestCase):
    def test_models_efforts_and_single_worker_limit(self):
        config = tomllib.loads((ROOT / 'providers/codex/config.toml').read_text(encoding='utf-8'))
        self.assertEqual((config['model'], config['model_reasoning_effort']), ('gpt-6.2-sol', 'medium'))
        self.assertEqual(config['agents']['max_concurrent_threads_per_session'], 1)
        expected = {'translator': ('gpt-6.2-sol', 'medium'), 'fonts': ('gpt-6.2-sol', 'high'),
                    'reviewer': ('gpt-6.2-sol', 'low'), 'helper': ('gpt-6-luna', 'medium')}
        for name, setting in expected.items():
            role = tomllib.loads((ROOT / f'providers/codex/agents/{name}.toml').read_text(encoding='utf-8'))
            self.assertEqual((role['model'], role['model_reasoning_effort']), setting)
            self.assertEqual(role['name'], name)
            self.assertTrue(role['developer_instructions'])

    def test_all_skill_entrypoints_and_packaging_templates_exist(self):
        for skill in (ROOT / '.agents/skills').iterdir():
            content = (skill / 'SKILL.md').read_text(encoding='utf-8')
            self.assertTrue(content.startswith('---\nname: '), str(skill))
            self.assertIn('\ndescription: ', content)
        for template in ('bepinex-portable/build.py', 'copy-installer/build.py'):
            self.assertTrue((ROOT / '.agents/skills/package/templates' / template).is_file())


if __name__ == '__main__':
    unittest.main()
