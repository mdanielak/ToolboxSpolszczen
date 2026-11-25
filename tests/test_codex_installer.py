"""Codex installation: synthetic projects, no model calls or user config writes."""
from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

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

    def test_install_and_repeat_are_idempotent(self):
        self.install()
        first = snapshot(self.game)
        result = self.install()
        self.assertEqual(result['changed'], 0)
        self.assertEqual(first, snapshot(self.game))
        self.assertEqual((self.game / installer.POINTER).read_text(encoding='utf-8').strip(), str(ROOT))
        self.assertFalse((self.game / '.opencode').exists())
        for role in ('translator', 'fonts', 'reviewer', 'helper'):
            self.assertTrue((self.game / f'.codex/agents/{role}.toml').is_file())
        for name in ('spolszcz', 'spolszcz-kontynuuj', 'spolszcz-review', 'spolszcz-lekcje',
                     'spolszcz-header-jpg', 'spolszcz-migruj-bepinex'):
            self.assertTrue((self.game / f'.agents/skills/{name}/SKILL.md').is_file())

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

    def fake_source(self):
        source = self.base / 'toolbox-kopia'
        shutil.copytree(ROOT / '.agents/skills', source / '.agents/skills',
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        shutil.copytree(ROOT / '.codex', source / '.codex',
                        ignore=shutil.ignore_patterns('toolbox-*', 'TOOLBOXSPOLSZCZEN.txt'))
        (source / 'providers/codex').mkdir(parents=True)
        shutil.copy2(ROOT / 'providers/codex/AGENTS.md', source / 'providers/codex/AGENTS.md')
        return source

    def test_engine_note_untouched_since_install_is_updated(self):
        source = self.fake_source()
        rel = '.agents/skills/game-recon/references/engines/unity.md'
        self.install(source=source)
        manifest = json.loads((self.game / installer.MANIFEST).read_text(encoding='utf-8'))
        self.assertIn(rel, manifest['engine_hashes'])
        (source / rel).write_bytes((source / rel).read_bytes() + b'\nNowa lekcja z innej gry.\n')
        result = self.install(source=source, update=True)
        self.assertEqual((self.game / rel).read_bytes(), (source / rel).read_bytes())
        self.assertNotIn(rel.replace('/', os.sep), result['preserved'])

    def test_engine_note_with_local_lesson_is_preserved_after_hash_install(self):
        source = self.fake_source()
        rel = '.agents/skills/game-recon/references/engines/unity.md'
        self.install(source=source)
        (self.game / rel).write_bytes((self.game / rel).read_bytes() + b'\nLokalna lekcja.\n')
        (source / rel).write_bytes((source / rel).read_bytes() + b'\nNowa lekcja z innej gry.\n')
        self.install(source=source, update=True)
        self.assertTrue((self.game / rel).read_bytes().endswith(b'Lokalna lekcja.\n'))
        # Kolejna aktualizacja nadal chroni lokalną wersję.
        self.install(source=source, update=True)
        self.assertTrue((self.game / rel).read_bytes().endswith(b'Lokalna lekcja.\n'))

    def test_old_manifest_without_hashes_updates_only_older_versions(self):
        self.install()
        manifest_path = self.game / installer.MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        del manifest['engine_hashes']
        manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
        engines = '.agents/skills/game-recon/references/engines/'
        older = self.game / (engines + 'unity.md')
        lines = (ROOT / (engines + 'unity.md')).read_bytes().splitlines(keepends=True)
        half = b''.join(lines[:len(lines) // 2]).replace(b'\r\n', b'\n')
        older.write_bytes(half.replace(b'\n', b'\r\n'))  # starsza wersja, inne końce linii
        local = self.game / (engines + 'godot.md')
        local.write_bytes((ROOT / (engines + 'godot.md')).read_bytes() + b'\nLokalna lekcja.\n')
        result = self.install(update=True)
        self.assertEqual(older.read_bytes(), (ROOT / (engines + 'unity.md')).read_bytes())
        self.assertEqual((result['backup'] / older.relative_to(self.game)).read_bytes(), half.replace(b'\n', b'\r\n'))
        self.assertTrue(local.read_bytes().endswith(b'Lokalna lekcja.\n'))

    def test_default_preserves_changed_local_skill(self):
        self.install()
        skill = self.game / '.agents/skills/translate/SKILL.md'
        skill.write_bytes(b'local instructions')
        self.install()
        self.assertEqual(skill.read_bytes(), b'local instructions')

    def test_foreign_config_refused_before_any_writes(self):
        config = self.game / '.codex/config.toml'
        config.parent.mkdir()
        config.write_text('model = "custom"\n', encoding='utf-8')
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
        self.assertFalse((self.game / '.codex').exists())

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

    def test_atomic_update_does_not_modify_other_hardlink(self):
        self.install()
        target = self.game / '.codex/workflow.md'
        target.write_bytes(b'local')
        outside = self.base / 'other-link'
        try:
            os.link(target, outside)
        except OSError as error:
            self.skipTest(str(error))
        self.install(update=True)
        self.assertEqual(outside.read_bytes(), b'local')
        self.assertNotEqual(target.read_bytes(), b'local')

    def test_link_destination_refused_if_supported(self):
        outside = self.base / 'outside'
        outside.mkdir()
        try:
            (self.game / '.codex').symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        with self.assertRaisesRegex(ValueError, 'Dowiazanie'):
            self.install()
        self.assertEqual(list(outside.iterdir()), [])

    def test_backup_failure_prevents_payload_writes(self):
        self.install()
        target = self.game / '.codex/workflow.md'
        target.write_bytes(b'local')
        with mock.patch.object(installer, 'write_atomic', side_effect=OSError('write denied')):
            with self.assertRaisesRegex(OSError, 'write denied'):
                self.install(update=True)
        self.assertEqual(target.read_bytes(), b'local')
        backups = list((self.game / '.codex').glob('toolbox-backup-*/.codex/workflow.md'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b'local')

    def test_windows_wrapper_and_error_exit_code(self):
        powershell = shutil.which('powershell') or shutil.which('pwsh')
        if not powershell:
            self.skipTest('PowerShell unavailable')
        command = [powershell, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                   str(ROOT / 'INSTALUJ-TOOLBOX-CODEX.ps1'), '--projekt']
        environment = dict(os.environ, PYTHONUTF8='1')
        good = subprocess.run([*command, str(self.game)], capture_output=True,
                              encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        bad = subprocess.run([*command, str(self.base / 'missing')], capture_output=True,
                             encoding='utf-8', errors='replace', env=environment, timeout=30)
        self.assertNotEqual(bad.returncode, 0)


class CodexConfigurationTests(unittest.TestCase):
    def test_models_efforts_and_single_worker_limit(self):
        config = tomllib.loads((ROOT / '.codex/config.toml').read_text(encoding='utf-8'))
        self.assertEqual((config['model'], config['model_reasoning_effort']), ('gpt-6-sol', 'medium'))
        self.assertEqual(config['agents']['max_concurrent_threads_per_session'], 1)
        expected = {'translator': ('gpt-6-sol', 'medium'), 'fonts': ('gpt-6-sol', 'high'),
                    'reviewer': ('gpt-6.2-sol', 'low'), 'helper': ('gpt-6-luna', 'medium')}
        for name, setting in expected.items():
            role = tomllib.loads((ROOT / f'.codex/agents/{name}.toml').read_text(encoding='utf-8'))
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
