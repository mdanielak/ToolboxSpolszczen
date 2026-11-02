"""Wyłącznie sztuczne repozytoria w katalogu tymczasowym; nigdy gry użytkownika."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

SCRIPT = Path(__file__).resolve().parents[1] / "SPRZATAJ-PROJEKTY.py"
spec = importlib.util.spec_from_file_location("project_cleanup", SCRIPT)
cleanup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cleanup)


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux /proc i dir_fd")
class CleanupTest(unittest.TestCase):
    def setUp(self):
        test_tmp = Path(tempfile.gettempdir()) / 'toolbox-tests'
        test_tmp.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="cleanup-test-", dir=test_tmp)
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.repo("Gra żółć_PolishTranslation")
        self.target = self.root / "work/package-tests-old"
        self.target.mkdir()
        (self.target / "game.assets").write_bytes(b"binary fixture\0" * 100)
        (self.target / "wynik.txt").write_text("PASS żółć", encoding="utf-8")
        (self.target / "test.py").write_text("# diagnostic\n", encoding="utf-8")
        self.records = self.base / "records"

    def repo(self, name):
        root = self.base / name
        root.mkdir()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        for name in ("docs", "tools", "translation", "work"):
            (root / name).mkdir()
        (root / ".gitignore").write_text("work/\n", encoding="utf-8")
        return root

    def plan(self):
        # Osobne testy busy używają rzeczywistego procesu potomnego.
        with mock.patch.object(cleanup, "busy", return_value=[]):
            return cleanup.scan([self.root], [])

    def apply(self, plan=None):
        with mock.patch.object(cleanup, "busy", return_value=[]):
            return cleanup.apply(plan or self.plan(), self.records)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)],
                              capture_output=True, text=True, cwd=self.base)

    def test_default_is_read_only(self):
        before = cleanup.snapshot(self.target)
        result = self.cli("--project", self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Nic nie usunięto", result.stdout)
        self.assertEqual(cleanup.snapshot(self.target), before)
        self.assertFalse(self.records.exists())

    def test_plan_and_confirmation_cli(self):
        plan = self.base / "plan.json"
        result = self.cli("--project", self.root, "--plan", plan)
        self.assertEqual(result.returncode, 0, result.stderr)
        token = cleanup.digest(plan.read_bytes())
        for options in ((), ("--idle",), ("--confirm", token),
                        ("--idle", "--confirm", "wrong")):
            result = self.cli("--apply", plan, *options)
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(self.target.exists())
        result = self.cli("--apply", plan, "--confirm", token, "--idle", "--records", self.records)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.target.exists())

    def test_plan_does_not_overwrite_existing_file(self):
        output = self.base / "plan.json"
        output.write_text("KEEP")
        self.assertNotEqual(self.cli("--project", self.root, "--plan", output).returncode, 0)
        self.assertEqual(output.read_text(encoding='utf-8'), "KEEP")

    def test_apply_preserves_verified_diagnostics_not_game_assets(self):
        result = self.apply()
        self.assertEqual(result['status'], 'completed')
        self.assertFalse(self.target.exists())
        with zipfile.ZipFile(result['entries'][0]['archive']) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read('files/wynik.txt').decode(), 'PASS żółć')
            self.assertIn('files/test.py', z.namelist())
            self.assertNotIn('files/game.assets', z.namelist())
            hashes = json.loads(z.read('SHA256.json'))
            for name, expected in hashes.items():
                self.assertEqual(cleanup.digest(z.read(name)), expected)
        self.assertEqual(len(list(self.records.glob('*/result.json'))), 1)

    def test_sources_packages_environments_and_backups_not_candidates(self):
        for rel in ('translation/pl.txt', 'docs/POSTEP.md', 'tools/build.py',
                    'work/original/game.assets', 'work/before-review/game.assets',
                    'work/integrated/game.assets', 'package/dist/old.zip',
                    'build/old-release/game.assets', '.venv/test',
                    '.opencode/toolbox-backup-x/notes.txt'):
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('KEEP')
        plan = self.plan()
        self.assertEqual([e['name'] for e in plan['entries']], [self.target.name])
        self.apply(plan)
        self.assertEqual((self.root / 'translation/pl.txt').read_text(encoding='utf-8'), 'KEEP')
        self.assertEqual((self.root / 'package/dist/old.zip').read_text(encoding='utf-8'), 'KEEP')

    def test_excluded_project_never_scanned(self):
        with mock.patch.object(cleanup, 'project', side_effect=AssertionError('must not inspect')):
            plan = cleanup.scan([self.root], [self.root])
        self.assertEqual(plan['entries'], [])
        tampered = self.plan()
        tampered['excluded'] = [str(self.root)]
        with self.assertRaises(cleanup.Refusal):
            self.apply(tampered)
        self.assertTrue(self.target.exists())

    def test_other_projects_not_selected(self):
        other = self.repo('SIMULACRA2_PolishTranslation')
        p = other / 'work/go-cache'
        p.mkdir()
        (p / 'keep').write_text('KEEP')
        self.apply()
        self.assertEqual((p / 'keep').read_text(encoding='utf-8'), 'KEEP')

    def test_git_tracked_files_block_cleanup(self):
        subprocess.run(['git', '-C', str(self.root), 'add', '-f', 'work/package-tests-old/wynik.txt'], check=True)
        plan = self.plan()
        self.assertEqual(plan['entries'], [])
        self.assertIn('śledzone', plan['skipped'][0]['reason'])

    def test_becoming_tracked_after_audit_skips(self):
        plan = self.plan()
        subprocess.run(['git', '-C', str(self.root), 'add', '-f', 'work/package-tests-old/wynik.txt'], check=True)
        result = self.apply(plan)
        self.assertEqual(result['entries'][0]['status'], 'skipped')
        self.assertTrue(self.target.exists())

    def test_not_ignored_blocks_cleanup(self):
        (self.root / '.gitignore').write_text('')
        self.assertEqual(self.plan()['entries'], [])

    def test_changed_file_even_with_restored_mtime_is_skipped(self):
        plan = self.plan()
        p = self.target / 'wynik.txt'
        s = p.stat()
        p.write_text('FAIL żółć', encoding='utf-8')
        os.utime(p, ns=(s.st_atime_ns, s.st_mtime_ns))
        result = self.apply(plan)
        self.assertEqual(result['entries'][0]['status'], 'skipped')
        self.assertTrue((self.target / 'game.assets').exists())

    def test_new_file_skips_whole_candidate(self):
        plan = self.plan()
        (self.target / 'new.asset').write_text('NEW')
        result = self.apply(plan)
        self.assertEqual(result['entries'][0]['status'], 'skipped')
        self.assertTrue((self.target / 'game.assets').exists())

    def test_symlink_inside_deleted_without_following(self):
        outside = self.base / 'outside'
        outside.mkdir()
        (outside / 'keep').write_text('KEEP')
        (self.target / 'link').symlink_to(outside, target_is_directory=True)
        (self.target / 'broken').symlink_to(self.base / 'missing')
        result = self.apply()
        self.assertEqual(result['status'], 'completed')
        self.assertEqual((outside / 'keep').read_text(encoding='utf-8'), 'KEEP')

    def test_candidate_symlink_refused(self):
        (self.root / 'work/go-cache').symlink_to(self.base, target_is_directory=True)
        plan = self.plan()
        self.assertEqual(len(plan['entries']), 1)
        self.assertEqual(len(plan['skipped']), 1)

    def test_parent_symlink_refused(self):
        other = self.base / 'other-work'
        (self.root / 'work').rename(other)
        (self.root / 'work').symlink_to(other, target_is_directory=True)
        with self.assertRaises(cleanup.Refusal):
            self.plan()

    def test_hardlinks_special_files_and_nested_instructions_block(self):
        p = self.target / 'linked'
        os.link(self.target / 'game.assets', p)
        self.assertEqual(self.plan()['entries'], [])
        p.unlink()
        os.mkfifo(p)
        self.assertEqual(self.plan()['entries'], [])
        p.unlink()
        (self.target / 'AGENTS.md').write_text('instructions')
        self.assertEqual(self.plan()['entries'], [])

    def test_mountpoint_refused(self):
        with mock.patch.object(cleanup, 'mounts', return_value=[self.target / 'mount']):
            self.assertEqual(self.plan()['entries'], [])

    def test_edited_plan_cannot_target_sources_or_escape_root(self):
        for name in ('../translation', 'original', 'go-cache/../original', '/tmp/x'):
            plan = self.plan()
            plan['entries'][0]['name'] = name
            with self.subTest(name=name), self.assertRaises(cleanup.Refusal):
                self.apply(plan)
        self.assertTrue(self.target.exists())

    def test_plan_with_wrong_project_rejected(self):
        plan = self.plan()
        plan['entries'][0]['project'] = str(self.base)
        with self.assertRaises(cleanup.Refusal):
            self.apply(plan)

    def test_duplicate_plan_entry_rejected(self):
        plan = self.plan()
        plan['entries'] *= 2
        with self.assertRaises(cleanup.Refusal):
            self.apply(plan)

    def test_records_inside_project_refused(self):
        self.records = self.root / 'work/cleanup-records'
        with self.assertRaises(cleanup.Refusal):
            self.apply()
        self.assertTrue(self.target.exists())

    def test_records_inside_excluded_project_refused(self):
        excluded = self.repo('Excluded_PolishTranslation')
        plan = self.plan()
        plan['excluded'] = [str(excluded)]
        self.records = excluded / 'work/records'
        with self.assertRaises(cleanup.Refusal):
            self.apply(plan)
        self.assertFalse(self.records.exists())

    def test_corrupt_archive_blocks_deletion(self):
        with mock.patch.object(zipfile.ZipFile, 'testzip', return_value='files/wynik.txt'):
            with self.assertRaises(cleanup.Refusal):
                self.apply()
        self.assertTrue((self.target / 'game.assets').exists())

    def test_change_after_archiving_skips_deletion(self):
        real = cleanup.archive
        def change(entry, output):
            count = real(entry, output)
            (self.target / 'new.asset').write_text('NEW')
            return count
        with mock.patch.object(cleanup, 'archive', side_effect=change):
            result = self.apply()
        self.assertEqual(result['entries'][0]['status'], 'skipped')
        self.assertTrue((self.target / 'game.assets').exists())

    def test_unknown_new_file_during_delete_is_not_removed(self):
        plan = self.plan()
        entry = plan['entries'][0]
        extra = self.target / 'new.asset'
        extra.write_text('KEEP')
        progress = {'removed_files': 0, 'released_blocks': 0}
        with self.assertRaises(OSError):
            cleanup.erase(entry, progress)
        self.assertEqual(extra.read_text(encoding='utf-8'), 'KEEP')

    def test_symlink_swap_after_audit_skips(self):
        plan = self.plan()
        original = self.target.with_name('retained-copy')
        self.target.rename(original)
        self.target.symlink_to(original, target_is_directory=True)
        result = self.apply(plan)
        self.assertEqual(result['entries'][0]['status'], 'skipped')
        self.assertTrue((original / 'game.assets').exists())

    def test_archive_failure_prevents_all_deletions(self):
        second = self.root / 'work/go-cache'
        second.mkdir()
        (second / 'data').write_text('cache')
        real = cleanup.archive
        calls = []
        def fail_second(entry, output):
            calls.append(entry)
            if len(calls) == 2:
                raise OSError('simulated disk full')
            return real(entry, output)
        with mock.patch.object(cleanup, 'archive', side_effect=fail_second):
            with self.assertRaises(OSError):
                self.apply()
        self.assertTrue(self.target.exists())
        self.assertTrue((second / 'data').exists())
        report = json.loads(next(self.records.glob('*/result.json')).read_text(encoding='utf-8'))
        self.assertEqual(report['status'], 'interrupted-or-failed')

    def test_partial_delete_is_reported_and_not_retried(self):
        def fail(entry, record):
            (self.target / 'game.assets').unlink()
            record['removed_files'] = 1
            raise OSError('simulated unlink failure')
        with mock.patch.object(cleanup, 'erase', side_effect=fail):
            with self.assertRaises(OSError):
                self.apply()
        report = json.loads(next(self.records.glob('*/result.json')).read_text(encoding='utf-8'))
        self.assertEqual(report['status'], 'interrupted-or-failed')
        self.assertEqual(report['entries'][0]['removed_files'], 1)
        self.assertTrue((self.target / 'wynik.txt').exists())

    def test_actual_open_file_process_blocks(self):
        child = subprocess.Popen([sys.executable, '-c',
            'import sys; f=open(sys.argv[1]); print("READY",flush=True); sys.stdin.read()',
            str(self.target / 'game.assets')], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            self.assertEqual(child.stdout.readline().strip(), b'READY')
            with self.assertRaises(cleanup.Refusal):
                cleanup.busy(self.target)
        finally:
            child.communicate(timeout=10)

    def test_unknown_version_and_nonproject_refused(self):
        plan = self.plan()
        plan['version'] = 99
        with self.assertRaises(cleanup.Refusal):
            self.apply(plan)
        (self.root / 'translation').rmdir()
        with self.assertRaises(cleanup.Refusal):
            self.plan()


if __name__ == '__main__':
    unittest.main()
