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
from unittest import mock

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
                     'spolszcz-header-jpg', 'spolszcz-migruj-bepinex'):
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

    def test_update_backs_up_tools_but_preserves_engine_notes_and_custom_skills(self):
        self.install()
        tool = self.game / '.agents/skills/review-text/templates/review_tools.py'
        tool.write_bytes(b'local tool')
        note = self.game / '.agents/skills/game-recon/references/engines/unity.md'
        note.write_bytes(b'local experience')
        custom = self.game / '.agents/skills/custom/SKILL.md'
        custom.parent.mkdir()
        custom.write_bytes(b'custom')
        result = self.install(update=True)
        self.assertEqual((result['backup'] / tool.relative_to(self.game)).read_bytes(), b'local tool')
        self.assertEqual(tool.read_bytes(), (ROOT / tool.relative_to(self.game)).read_bytes())
        self.assertEqual(note.read_bytes(), b'local experience')
        self.assertEqual(custom.read_bytes(), b'custom')
        self.assertEqual(self.install(update=True)['changed'], 0)

    def test_default_preserves_changed_local_skill(self):
        self.install()
        skill = self.game / '.agents/skills/translate/SKILL.md'
        skill.write_bytes(b'local instructions')
        self.install()
        self.assertEqual(skill.read_bytes(), b'local instructions')

    def test_foreign_subagents_config_refused_before_any_writes(self):
        subagents = self.game / '.agents/subagents.json'
        subagents.parent.mkdir()
        subagents.write_text('{"custom": true}\n', encoding='utf-8')
        before = snapshot(self.game)
        for update in (False, True):
            with self.assertRaisesRegex(ValueError, 'wlasny'):
                self.install(update=update)
            self.assertEqual(snapshot(self.game), before)

    def test_file_directory_conflict_refused_without_partial_install(self):
        conflict = self.game / '.agents/skills/translate/SKILL.md'
        conflict.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'Konflikt'):
            self.install()
        self.assertFalse((self.game / installer.MANIFEST).exists())

    def test_source_change_requires_explicit_flag_and_has_backup(self):
        self.install()
        pointer = self.game / installer.POINTER
        pointer.write_text('X:/old-toolbox\n', encoding='utf-8')
        before = snapshot(self.game)
        with self.assertRaisesRegex(ValueError, 'Inne zrodlo'):
            self.install(update=True)
        self.assertEqual(before, snapshot(self.game))
        result = self.install(update=True, change_source=True)
        self.assertEqual((result['backup'] / installer.POINTER).read_text(encoding='utf-8'), 'X:/old-toolbox\n')

    def test_nested_source_or_destination_refused(self):
        with self.assertRaisesRegex(ValueError, 'oddzielnymi'):
            installer.install(ROOT)
        nested = self.base / 'source'
        nested.mkdir()
        with self.assertRaisesRegex(ValueError, 'oddzielnymi'):
            installer.install(self.base, source=nested)

    def test_malformed_agents_block_refused_before_writes(self):
        (self.game / 'AGENTS.md').write_text(installer.START, encoding='utf-8')
        before = snapshot(self.game)
        with self.assertRaisesRegex(ValueError, 'znaczniki'):
            self.install()
        self.assertEqual(before, snapshot(self.game))

    def test_backup_failure_prevents_payload_writes(self):
        self.install()
        target = self.game / '.agents/workflow.md'
        target.write_bytes(b'local')
        with mock.patch.object(installer, 'write_atomic', side_effect=OSError('write denied')):
            with self.assertRaisesRegex(OSError, 'write denied'):
                self.install(update=True)
        self.assertEqual(target.read_bytes(), b'local')
        backups = list((self.game / '.agents').glob('toolbox-backup-*/.agents/workflow.md'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b'local')

    def test_windows_wrapper_and_error_exit_code(self):
        powershell = shutil.which('powershell') or shutil.which('pwsh')
        if not powershell:
            self.skipTest('PowerShell unavailable')
        command = [powershell, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                   str(ROOT / 'INSTALUJ-TOOLBOX-AGY.ps1'), '--projekt']
        environment = dict(os.environ, PYTHONUTF8='1')
        good = subprocess.run([*command, str(self.game)], capture_output=True,
                              encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        bad = subprocess.run([*command, str(self.base / 'missing')], capture_output=True,
                             encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertNotEqual(bad.returncode, 0)


class AntigravityConfigurationTests(unittest.TestCase):
    def test_subagents_models_and_single_writer_policy(self):
        cfg = json.loads((ROOT / '.agents/subagents.json').read_text(encoding='utf-8'))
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
            'helper': 'inherit',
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

    def test_fonts_does_not_run_on_default_xhigh(self):
        """Bez Effort Argon działa na najwyższym poziomie rozumowania (xhigh) -
        w sesji Windblown to było ~1,1 mln tokenów wejścia na sam etap fontów."""
        cfg = json.loads((ROOT / '.agents/subagents.json').read_text(encoding='utf-8'))
        self.assertEqual(cfg['subagents']['fonts'].get('Effort'), 'medium')
        self.assertIn('FontPL', cfg['subagents']['fonts']['SystemPrompt'])

    def test_workflow_contains_token_optimizations_and_native_tools(self):
        workflow = (ROOT / '.agents/workflow.md').read_text(encoding='utf-8')
        for marker in ('define_subagent', 'invoke_subagent', 'send_message',
                       'ask_question', 'research', 'image-generator',
                       'Progressive Disclosure', '.agents/TOOLBOXSPOLSZCZEN.txt'):
            self.assertIn(marker, workflow)

    def test_providers_directory_layout_is_complete_and_in_sync(self):
        self.assertEqual(
            (ROOT / 'providers/antigravity/subagents.json').read_text(encoding='utf-8'),
            (ROOT / '.agents/subagents.json').read_text(encoding='utf-8'),
        )
        self.assertEqual(
            (ROOT / 'providers/antigravity/workflow.md').read_text(encoding='utf-8'),
            (ROOT / '.agents/workflow.md').read_text(encoding='utf-8'),
        )
        self.assertEqual(
            (ROOT / 'providers/codex/config.toml').read_text(encoding='utf-8'),
            (ROOT / '.codex/config.toml').read_text(encoding='utf-8'),
        )
        self.assertEqual(
            (ROOT / 'providers/codex/workflow.md').read_text(encoding='utf-8'),
            (ROOT / '.codex/workflow.md').read_text(encoding='utf-8'),
        )
        for role in ('translator', 'fonts', 'reviewer', 'helper'):
            self.assertEqual(
                (ROOT / f'providers/codex/agents/{role}.toml').read_text(encoding='utf-8'),
                (ROOT / f'.codex/agents/{role}.toml').read_text(encoding='utf-8'),
            )

    def test_sync_providers_reports_no_drift(self):
        """Każda kopia w providers/ (także blok ról w AGENTS.md) = źródło."""
        import importlib.util
        spec = importlib.util.spec_from_file_location('sync_providers', ROOT / 'tools/sync_providers.py')
        sync = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sync)
        for path, text in sync.plan():
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertEqual(path.read_text(encoding='utf-8'), text,
                                 'uruchom: python3 tools/sync_providers.py')


if __name__ == '__main__':
    unittest.main()
