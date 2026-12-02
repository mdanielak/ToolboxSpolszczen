"""Wspólny rdzeń instalatora toolboxa: każde zachowanie sprawdzane dla wszystkich trzech providerów.

Sztuczne katalogi gier w katalogu tymczasowym; bez sieci, modeli i prawdziwych bibliotek Steama.
"""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import install_toolbox  # noqa: E402
import install_toolbox_agy  # noqa: E402
import install_toolbox_claude  # noqa: E402
import toolbox_install_common as common  # noqa: E402

PROVIDERS = {'codex': install_toolbox, 'antigravity': install_toolbox_agy, 'claude': install_toolbox_claude}
ENGINES = Path('game-recon/references/engines')


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob('*') if p.is_file()}


class InstallCoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='toolbox-core-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def each_provider(self):
        """(nazwa, moduł, świeży katalog gry) dla każdego providera, w subTest."""
        for name, module in PROVIDERS.items():
            with self.subTest(provider=name):
                game = self.base / name / 'Gra żółć [PL] ze spacjami'
                game.mkdir(parents=True)
                yield name, module, game

    @staticmethod
    def install(module, game, **kwargs):
        with redirect_stdout(io.StringIO()):
            return module.install(game, **kwargs)

    def fake_source(self, module, name):
        source = self.base / f'toolbox-kopia-{name}'
        shutil.copytree(ROOT / '.agents/skills', source / '.agents/skills',
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        shutil.copytree(ROOT / module.PROFILE.provider_dir, source / module.PROFILE.provider_dir)
        return source

    def skill(self, module, relative):
        return module.PROFILE.skills_target / relative

    def test_install_and_repeat_are_idempotent(self):
        for _, module, game in self.each_provider():
            self.install(module, game)
            first = snapshot(game)
            self.assertEqual(self.install(module, game)['changed'], 0)
            self.assertEqual(first, snapshot(game))
            self.assertEqual((game / module.POINTER).read_text(encoding='utf-8').strip(), str(ROOT))
            for name in ('spolszcz', 'spolszcz-kontynuuj', 'spolszcz-review', 'spolszcz-lekcje',
                         'ocen-spolszczenie-smart', 'fontpl-v2', 'translate'):
                self.assertTrue((game / self.skill(module, f'{name}/SKILL.md')).is_file())
            for _, target in module.PROFILE.provider_files:
                self.assertTrue((game / target).is_file())

    def test_update_backs_up_tools_but_preserves_engine_notes_and_custom_skills(self):
        for _, module, game in self.each_provider():
            self.install(module, game)
            tool = game / self.skill(module, 'spolszcz-review/templates/review_tools.py')
            tool.write_bytes(b'local tool')
            note = game / self.skill(module, ENGINES / 'unity.md')
            note.write_bytes(b'local experience')
            custom = game / self.skill(module, 'custom/SKILL.md')
            custom.parent.mkdir()
            custom.write_bytes(b'custom')
            result = self.install(module, game, update=True)
            self.assertEqual((result['backup'] / tool.relative_to(game)).read_bytes(), b'local tool')
            source = ROOT / '.agents/skills/spolszcz-review/templates/review_tools.py'
            self.assertEqual(tool.read_bytes(), source.read_bytes())
            self.assertEqual(note.read_bytes(), b'local experience')
            self.assertEqual(custom.read_bytes(), b'custom')
            self.assertEqual(self.install(module, game, update=True)['changed'], 0)

    def test_default_preserves_changed_local_skill(self):
        for _, module, game in self.each_provider():
            self.install(module, game)
            skill = game / self.skill(module, 'translate/SKILL.md')
            skill.write_bytes(b'local instructions')
            self.install(module, game)
            self.assertEqual(skill.read_bytes(), b'local instructions')

    def test_engine_note_untouched_since_install_is_updated(self):
        for name, module, game in self.each_provider():
            source = self.fake_source(module, name)
            rel = (Path('.agents/skills') / ENGINES / 'unity.md')
            installed = self.skill(module, ENGINES / 'unity.md')
            self.install(module, game, source=source)
            manifest = json.loads((game / module.MANIFEST).read_text(encoding='utf-8'))
            self.assertIn(installed.as_posix(), manifest['engine_hashes'])
            (source / rel).write_bytes((source / rel).read_bytes() + b'\nNowa lekcja z innej gry.\n')
            result = self.install(module, game, source=source, update=True)
            self.assertEqual((game / installed).read_bytes(), (source / rel).read_bytes())
            self.assertNotIn(str(installed), result['preserved'])

    def test_file_removed_from_toolbox_is_reported_not_deleted(self):
        for name, module, game in self.each_provider():
            source = self.fake_source(module, name)
            removed = Path('.agents/skills/translate/references/typowe-bledy.md')
            self.install(module, game, source=source)
            (source / removed).unlink()
            installed = self.skill(module, 'translate/references/typowe-bledy.md')
            result = self.install(module, game, source=source, update=True)
            self.assertEqual(result['orphans'], [installed.as_posix()])
            self.assertTrue((game / installed).is_file())
            # Zgłaszany przy każdej aktualizacji, aż autor usunie go ręcznie.
            self.assertEqual(self.install(module, game, source=source, update=True)['orphans'], [installed.as_posix()])
            (game / installed).unlink()
            self.assertEqual(self.install(module, game, source=source, update=True)['orphans'], [])

    def test_engine_note_with_local_lesson_is_preserved_after_hash_install(self):
        for name, module, game in self.each_provider():
            source = self.fake_source(module, name)
            rel = Path('.agents/skills') / ENGINES / 'unity.md'
            installed = game / self.skill(module, ENGINES / 'unity.md')
            self.install(module, game, source=source)
            installed.write_bytes(installed.read_bytes() + b'\nLokalna lekcja.\n')
            (source / rel).write_bytes((source / rel).read_bytes() + b'\nNowa lekcja z innej gry.\n')
            for _ in range(2):  # kolejna aktualizacja nadal chroni lokalną wersję
                self.install(module, game, source=source, update=True)
                self.assertTrue(installed.read_bytes().endswith(b'Lokalna lekcja.\n'))

    def test_old_manifest_without_hashes_updates_only_older_versions(self):
        for _, module, game in self.each_provider():
            self.install(module, game)
            manifest_path = game / module.MANIFEST
            manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
            del manifest['engine_hashes']
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            source_note = ROOT / '.agents/skills' / ENGINES / 'unity.md'
            older = game / self.skill(module, ENGINES / 'unity.md')
            lines = source_note.read_bytes().splitlines(keepends=True)
            half = b''.join(lines[:len(lines) // 2]).replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
            older.write_bytes(half)  # starsza wersja, inne końce linii
            local = game / self.skill(module, ENGINES / 'godot.md')
            local.write_bytes(local.read_bytes() + b'\nLokalna lekcja.\n')
            result = self.install(module, game, update=True)
            self.assertEqual(older.read_bytes(), source_note.read_bytes())
            self.assertEqual((result['backup'] / older.relative_to(game)).read_bytes(), half)
            self.assertTrue(local.read_bytes().endswith(b'Lokalna lekcja.\n'))

    def test_foreign_protected_config_refused_before_any_writes(self):
        for _, module, game in self.each_provider():
            protected = game / module.PROFILE.protected
            protected.parent.mkdir(parents=True)
            protected.write_text('obca konfiguracja\n', encoding='utf-8')
            before = snapshot(game)
            for update in (False, True):
                with self.assertRaisesRegex(ValueError, 'wlasny'):
                    self.install(module, game, update=update)
                self.assertEqual(snapshot(game), before)

    def test_file_directory_conflict_refused_without_partial_install(self):
        for _, module, game in self.each_provider():
            (game / self.skill(module, 'translate/SKILL.md')).mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, 'Konflikt'):
                self.install(module, game)
            self.assertFalse((game / module.MANIFEST).exists())

    def test_source_change_requires_explicit_flag_and_has_backup(self):
        for _, module, game in self.each_provider():
            self.install(module, game)
            pointer = game / module.POINTER
            pointer.write_text('X:/old-toolbox\n', encoding='utf-8')
            before = snapshot(game)
            with self.assertRaisesRegex(ValueError, 'Inne zrodlo'):
                self.install(module, game, update=True)
            self.assertEqual(before, snapshot(game))
            result = self.install(module, game, update=True, change_source=True)
            self.assertEqual((result['backup'] / module.POINTER).read_text(encoding='utf-8'), 'X:/old-toolbox\n')

    def test_nested_source_or_destination_refused(self):
        for _, module, _game in self.each_provider():
            with self.assertRaisesRegex(ValueError, 'oddzielnymi'):
                module.install(ROOT)
            nested = self.base / 'source'
            nested.mkdir(exist_ok=True)
            with self.assertRaisesRegex(ValueError, 'oddzielnymi'):
                module.install(self.base, source=nested)

    def test_malformed_marker_block_refused_before_writes_and_names_the_document(self):
        for _, module, game in self.each_provider():
            document = module.PROFILE.agents_doc
            (game / document).write_text(common.markers(module.PROFILE.marker_tag)[0], encoding='utf-8')
            before = snapshot(game)
            with self.assertRaisesRegex(ValueError, f'znaczniki toolboxa w {document.as_posix()}'):
                self.install(module, game)
            self.assertEqual(before, snapshot(game))

    def test_write_failure_after_backup_prevents_payload_writes(self):
        def denied(path, data):
            raise OSError('write denied')

        for _, module, game in self.each_provider():
            self.install(module, game)
            workflow = next(target for name, target in module.PROFILE.provider_files if name == 'workflow.md')
            target = game / workflow
            target.write_bytes(b'local')
            with self.assertRaisesRegex(OSError, 'write denied'):
                self.install(module, game, update=True, write=denied)
            self.assertEqual(target.read_bytes(), b'local')
            backups = list((game / module.PROFILE.backup_root).glob(f'toolbox-backup-*/{workflow.as_posix()}'))
            self.assertEqual([b.read_bytes() for b in backups], [b'local'])

    def test_crlf_toolbox_copy_installs_the_same_provider_files(self):
        for name, module, game in self.each_provider():
            source = self.fake_source(module, name)
            for path in (source / module.PROFILE.provider_dir).rglob('*'):
                if path.is_file():
                    path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
            self.install(module, game, source=source)
            for provider_name, target in module.PROFILE.provider_files:
                original = (ROOT / module.PROFILE.provider_dir / provider_name).read_bytes()
                self.assertEqual((game / target).read_bytes(), original.replace(b'\r\n', b'\n'))
            self.assertNotIn(b'\r\n', (game / module.PROFILE.agents_doc).read_bytes())

    def require_link(self, kind):
        probe, link = self.base / f'probe-{kind}', self.base / f'probe-{kind}-link'
        probe.mkdir()
        try:
            if kind == 'hard':
                (probe / 'f').write_bytes(b'')
                os.link(probe / 'f', link)
            else:
                link.symlink_to(probe, target_is_directory=True)
        except OSError as error:
            self.skipTest(f'Dowiązania ({kind}) niedostępne: {error}')

    def test_atomic_update_does_not_modify_other_hardlink(self):
        self.require_link('hard')
        for _, module, game in self.each_provider():
            self.install(module, game)
            target = game / module.PROFILE.provider_files[-1][1]
            target.write_bytes(b'local')
            outside = game.parent / 'other-link'
            os.link(target, outside)
            self.install(module, game, update=True)
            self.assertEqual(outside.read_bytes(), b'local')
            self.assertNotEqual(target.read_bytes(), b'local')

    def test_link_destination_refused_if_supported(self):
        self.require_link('symbolic')
        for _, module, game in self.each_provider():
            outside = game.parent / 'outside'
            outside.mkdir()
            (game / module.PROFILE.backup_root).symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'Dowiazanie'):
                self.install(module, game)
            self.assertEqual(list(outside.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
