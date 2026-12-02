"""Exercise native Codex tools at their installed paths, with synthetic data."""
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / '.agents/skills'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


review = load('codex_review', SKILLS / 'spolszcz-review/templates/review_tools.py')
adapter = load('codex_review_adapter', SKILLS / 'spolszcz-review/templates/review_adapter.py')
builder = load('codex_bepinex', SKILLS / 'package/templates/bepinex-portable/build.py')


class CodexValidationTests(unittest.TestCase):
    def run_validation(self, rows, limit=20):
        output = io.StringIO()
        with mock.patch.object(review, 'load', return_value=rows), redirect_stdout(output):
            review.cmd_validate(limit)
        return output.getvalue()

    def test_valid_text_and_unchanged_names(self):
        output = self.run_validation([['a', 'Hello {name}', 'Cześć {name}'],
                                      ['b', 'Steam', 'Steam'], ['c', '', '']])
        self.assertIn('wiersze=3', output)
        self.assertIn('błędy=0', output)
        self.assertIn('PL==EN=2', output)
        self.assertNotIn('Cześć', output)

    def test_bad_placeholders_and_missing_translation_fail(self):
        for rows in ([['a', 'Hello {name}', 'Cześć']], [['a', 'Hello', '']]):
            with self.assertRaisesRegex(ValueError, 'walidacja'):
                self.run_validation(rows)

    def test_nested_tags_and_unnumbered_printf_order(self):
        for text in ('<b><i>{n}</b></i>', '<i><b>{n}</b></i>'):
            with self.assertRaises(ValueError):
                self.run_validation([['a', '<b><i>{n}</i></b>', text]])
        with self.assertRaises(ValueError):
            self.run_validation([['a', '%s %d', '%d %s']])

    def test_error_output_is_bounded(self):
        output = io.StringIO()
        with mock.patch.object(review, 'load', return_value=[
                [str(i), 'Name {name}', 'Imię'] for i in range(100)]), redirect_stdout(output):
            with self.assertRaisesRegex(ValueError, '100'):
                review.cmd_validate(3)
        self.assertEqual(len(output.getvalue().splitlines()), 5)
        self.assertIn('pominięte_błędy=97', output.getvalue())

    def test_invalid_limit_and_nontext_values(self):
        with self.assertRaises(ValueError):
            self.run_validation([], 0)
        with self.assertRaisesRegex(ValueError, 'walidacja'):
            self.run_validation([['a', 'x', None]])

    def test_batch_validation_does_not_fail_on_future_untranslated_rows(self):
        rows = [['a', 'Hello {n}', 'Cześć {n}'], ['b', 'Go', 'Idź'], ['c', 'Later', '']]
        with mock.patch.object(review, 'load', return_value=rows), redirect_stdout(io.StringIO()):
            review.cmd_validate(20, 'a', 'b')
            with self.assertRaisesRegex(ValueError, 'walidacja'):
                review.cmd_validate()

    def test_unknown_reversed_or_ambiguous_batch_ids_fail(self):
        for rows, start, end in (([['a', '', '']], 'missing', 'a'),
                                 ([['a', '', ''], ['b', '', '']], 'b', 'a'),
                                 ([['a', '', ''], ['a', '', '']], 'a', 'a')):
            with mock.patch.object(review, 'load', return_value=rows):
                with self.assertRaises(ValueError):
                    review.cmd_validate(20, start, end)

    def test_default_adapter_rejects_duplicate_or_unknown_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            en, pl = Path(tmp) / 'en.json', Path(tmp) / 'pl.json'
            en.write_text('{"a":"Hello"}', encoding='utf-8')
            with mock.patch.object(adapter, 'EN', en), mock.patch.object(adapter, 'PL', pl):
                for data in ('{"a":"Cześć","a":"Hej"}', '{"a":"Cześć","foreign":"Obcy"}'):
                    pl.write_text(data, encoding='utf-8')
                    with self.assertRaises(ValueError):
                        adapter.load()

    def test_command_works_in_project_and_never_changes_data(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            script = project / 'tools/review_tools.py'
            script.parent.mkdir()
            shutil.copyfile(SKILLS / 'spolszcz-review/templates/review_tools.py', script)
            shutil.copyfile(SKILLS / 'spolszcz-review/templates/review_adapter.py',
                            script.parent / 'review_adapter.py')
            for language, data in (('en', {'a': 'Hello {name}'}), ('pl', {'a': 'Cześć {name}'})):
                path = project / f'translation/{language}/strings.json'
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
            before = {p: p.read_bytes() for p in project.rglob('*') if p.is_file()}
            good = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(script), 'validate'],
                                  capture_output=True, encoding='utf-8', timeout=15)
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            self.assertEqual(before, {p: p.read_bytes() for p in project.rglob('*') if p.is_file()})
            bad_pl = project / 'translation/pl/strings.json'
            bad_pl.write_text('{"a": "brak parametru"}', encoding='utf-8')
            bad = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(script), 'validate'],
                                 capture_output=True, encoding='utf-8', timeout=15)
            self.assertNotEqual(bad.returncode, 0)


class CodexPortableTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='codex-portable-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.runtime = self.root / 'runtime'
        self.plugin = self.root / 'plugin'
        self.out = self.root / 'release.zip'
        self.write(self.runtime, 'BepInEx/core/BepInEx.dll', b'fake core')
        self.write(self.runtime, 'winhttp.dll', b'fake loader')
        self.write(self.runtime, 'doorstop_config.ini', b'enabled=true')
        self.write(self.plugin, 'MyMod/MyMod.dll', b'fake plugin')
        self.write(self.plugin, 'MyMod/data/pl.json', b'{}')

    @staticmethod
    def write(root, relative, data):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def build(self, **kwargs):
        with redirect_stdout(io.StringIO()):
            return builder.create(self.runtime, self.plugin, 'Gra', 'win-x64-mono', self.out, **kwargs)

    def test_zip_has_plugin_and_manifest_and_valid_crc(self):
        self.build()
        with zipfile.ZipFile(self.out) as archive:
            self.assertIsNone(archive.testzip())
            self.assertIn('manifest.json', archive.namelist())
            self.assertIn('BepInEx/plugins/MyMod/MyMod.dll', archive.namelist())

    def test_bundles_require_explicit_opt_in(self):
        self.write(self.plugin, 'MyMod/assets/font-pl.bundle', b'custom')
        with self.assertRaisesRegex(ValueError, 'allow-pl-bundles'):
            self.build()
        self.assertFalse(self.out.exists())
        self.build(allow_pl_bundles=True)

    def test_reserved_names_and_part_file_are_preserved(self):
        self.write(self.runtime, 'MANIFEST.JSON', b'user content')
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.out.exists())

    def test_all_native_python_tools_compile(self):
        for path in SKILLS.rglob('*.py'):
            compile(path.read_bytes(), str(path), 'exec')


if __name__ == '__main__':
    unittest.main()
