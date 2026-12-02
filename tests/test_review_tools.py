"""Testy szablonu review_tools na sztucznym projekcie w katalogu tymczasowym."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / '.agents/skills/spolszcz-review/templates/review_tools.py'
ADAPTER = SCRIPT.parent / 'review_adapter.py'
MARKER = '<!-- tabela: docs/review-fix01.json -->'


TEST_TMP = Path(tempfile.gettempdir()) / 'toolbox-tests'


class ReviewToolsTest(unittest.TestCase):
    def setUp(self):
        TEST_TMP.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=TEST_TMP)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for directory in ('tools', 'docs', 'translation/en', 'translation/pl'):
            (self.root / directory).mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.root / 'tools/review_tools.py')
        shutil.copyfile(ADAPTER, self.root / 'tools/review_adapter.py')
        self.en = self.root / 'translation/en/strings.json'
        self.pl = self.root / 'translation/pl/strings.json'
        self.review = self.root / 'docs/REVIEW.md'
        self.fix = self.root / 'docs/review-fix01.json'
        self.write_json(self.en, {'a': 'Hello {name}', 'b': 'Go', 'proper': 'Ada'})
        self.write_json(self.pl, {'a': 'Witaj {name}', 'b': 'Idź', 'proper': 'Ada'})
        self.review.write_text(MARKER + '\n<!-- /tabela -->\n', encoding='utf-8')

    @staticmethod
    def write_json(path, data):
        path.write_text(json.dumps(data, ensure_ascii=False) + '\n', encoding='utf-8')

    def run_tool(self, optimized, *args):
        env = dict(os.environ, TMPDIR=str(TEST_TMP), PYTHONDONTWRITEBYTECODE='1')
        return subprocess.run([sys.executable, '-B', *(['-O'] if optimized else []),
                               str(self.root / 'tools/review_tools.py'), *args],
                              capture_output=True, text=True, encoding='utf-8', env=env, cwd=self.root,
                              check=False)

    def assert_failed_unchanged(self, optimized, args, message):
        original = self.pl.read_bytes(), self.review.read_bytes()
        result = self.run_tool(optimized, *args)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(message, result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), original)

    def import_tool(self):
        """Załaduj kopię skryptu z ROOT testowego projektu, bez uruchamiania CLI."""
        spec = importlib.util.spec_from_file_location('fixture_review_tools',
                                                   self.root / 'tools/review_tools.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def backups(self, path):
        return sorted(path.parent.glob(f'.{path.name}.review-*.bak'))

    def assert_backup(self, path, original):
        copies = self.backups(path)
        self.assertEqual(len(copies), 1, copies)
        self.assertEqual(copies[0].read_bytes(), original)
        return copies[0]

    def set_fix(self, key, old, new):
        self.write_json(self.fix, [[key, old, new, 'zalecana']])

    def old_monolith(self):
        """Stara kopia sprzed podziału: prelude + sekcja ADAPTER + część ogólna w jednym pliku."""
        adapter = ADAPTER.read_text(encoding='utf-8')
        section = adapter[adapter.index('# --- ADAPTER'):]
        return ('"""Stary review_tools."""\nimport json\nimport re\nfrom pathlib import Path\n\n'
                "ROOT = Path(__file__).resolve().parents[1]\nREVIEW = ROOT / 'docs/REVIEW.md'\n\n"
                + section + '\n\nGRADES = ()  # część ogólna starej wersji\n')

    def test_missing_adapter_fails_with_migration_hint(self):
        (self.root / 'tools/review_adapter.py').unlink()
        result = self.run_tool(False, 'validate')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('review_adapter.py', result.stderr)
        self.assertIn('migruj', result.stderr)
        self.assertNotIn('Traceback', result.stderr)

    def test_migrate_extracts_adapter_from_old_monolith(self):
        adapter = self.root / 'tools/review_adapter.py'
        expected = self.run_tool(False, 'validate').stdout
        adapter.unlink()
        old = self.root / 'tools/review_tools_stary.py'
        old.write_text(self.old_monolith(), encoding='utf-8')
        result = self.run_tool(False, 'migruj', 'tools/review_tools_stary.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('def render(rows)', adapter.read_text(encoding='utf-8'))
        self.assertNotIn('GRADES', adapter.read_text(encoding='utf-8'))
        self.assertEqual(self.run_tool(False, 'validate').stdout, expected)
        again = self.run_tool(False, 'migruj', 'tools/review_tools_stary.py')
        self.assertNotEqual(again.returncode, 0)
        self.assertIn('już istnieje', again.stderr)

    def test_migrate_refuses_file_without_adapter_section(self):
        (self.root / 'tools/review_adapter.py').unlink()
        old = self.root / 'tools/review_tools_stary.py'
        old.write_text('def load():\n    return []\n', encoding='utf-8')
        result = self.run_tool(False, 'migruj', 'tools/review_tools_stary.py')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('ADAPTER', result.stderr)
        self.assertFalse((self.root / 'tools/review_adapter.py').exists())

    def test_size_reads_old_monolith_given_as_adapter_path(self):
        (self.root / 'tools/review_adapter.py').unlink()
        (self.root / 'tools/review_tools_stary.py').write_text(self.old_monolith(), encoding='utf-8')
        result = self.run_tool(False, 'rozmiar', 'tools/review_tools_stary.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('wpisy: 3', result.stdout)
        self.assertIn('tryb: zwykły', result.stdout)

    def test_size_counts_english_words_before_translation(self):
        self.write_json(self.en, {'a': 'Hello {name}, my friend', 'b': 'Go', 'empty': '', 'proper': 'Ada'})
        self.write_json(self.pl, {'a': '', 'b': 'Go', 'empty': '', 'proper': 'Ada'})
        result = self.run_tool(False, 'rozmiar')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('wpisy: 3', result.stdout)
        self.assertIn('słowa EN: 6', result.stdout)
        self.assertIn('znaki EN: 28', result.stdout)
        self.assertIn('tryb: zwykły', result.stdout)

    def test_size_switches_to_large_game_mode_above_word_threshold(self):
        import contextlib
        import io
        module = self.import_tool()
        for words, expected in ((100_000, 'tryb: zwykły'), (100_001, 'tryb: duża gra, ok. 3 porcje')):
            rows = [['k', 'słowo ' * words, '']]
            output = io.StringIO()
            with self.subTest(words=words), mock.patch.object(module, 'load', return_value=rows), \
                    contextlib.redirect_stdout(output):
                module.cmd_size()
            self.assertIn(expected, output.getvalue())

    def test_pending_refuses_without_writes_and_retry_succeeds(self):
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                self.write_json(self.fix, [['a', 'Witaj', 'Cześć', 'zalecana'],
                                           ['b', 'Idź', 'Rusz', 'do decyzji']])
                self.assert_failed_unchanged(optimized, ('apply', 'docs/review-fix01.json'), 'do decyzji')
                data = json.loads(self.fix.read_text(encoding='utf-8'))
                data[1][3] = 'odrzucona'
                self.write_json(self.fix, data)
                result = self.run_tool(optimized, 'apply', 'docs/review-fix01.json')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(self.pl.read_text(encoding='utf-8'))['a'], 'Cześć {name}')
                self.assertEqual(json.loads(self.pl.read_text(encoding='utf-8'))['b'], 'Idź')
                self.assertIn(MARKER.replace(' -->', ' nałożone -->'), self.review.read_text(encoding='utf-8'))
                self.assert_failed_unchanged(optimized, ('apply', 'docs/review-fix01.json'), 'już nałożone')
                self.write_json(self.pl, {'a': 'Witaj {name}', 'b': 'Idź', 'proper': 'Ada'})
                self.review.write_text(MARKER + '\n<!-- /tabela -->\n', encoding='utf-8')

    def test_fragments_tokens_and_invalid_keys(self):
        for optimized in (False, True):
            for item, message in ((['a', 'brak', 'X', 'zalecana'], 'fragment'),
                                  (['a', 'Witaj', 'X', 'zalecana'], 'fragment'),
                                  (['a', '{name}', 'imię', 'zalecana'], 'placeholdery'),
                                  (['a', 'Witaj', 'Witaj {extra}', 'zalecana'], 'placeholdery'),
                                  (['unknown', 'X', 'Y', 'zalecana'], 'brak klucza')):
                with self.subTest(optimized=optimized, item=item):
                    entries = [['b', 'Idź', 'Rusz', 'zalecana'], item]
                    if message == 'fragment' and item[1] == 'Witaj':
                        self.write_json(self.pl, {'a': 'Witaj Witaj {name}', 'b': 'Idź'})
                    self.write_json(self.fix, entries)
                    self.assert_failed_unchanged(optimized, ('apply', 'docs/review-fix01.json'), message)
                    self.assert_failed_unchanged(optimized, ('check', 'docs/review-fix01.json'), message)
                    self.write_json(self.pl, {'a': 'Witaj {name}', 'b': 'Idź', 'proper': 'Ada'})

    def test_malformed_proposals_sizes_and_indices(self):
        for optimized in (False, True):
            bad = [None, {}, 'tekst', [['a', 'Witaj', 'X']],
                   [['a', '', 'X', 'zalecana']], [['a', 1, 'X', 'zalecana']],
                   [['a', 'Witaj', None, 'zalecana']], [['a', 'Witaj', 'X', 'inna']],
                   [['a', 'Witaj', 'X', 'zalecana', 1]],
                   [['a', 'Witaj', 'X', 'zalecana', '', 'nadmiar']]]
            for data in bad:
                with self.subTest(optimized=optimized, data=data):
                    self.write_json(self.fix, data)
                    self.assert_failed_unchanged(optimized, ('apply', 'docs/review-fix01.json'), 'propozycj')
            for args, message in ((('batches', '0'), 'rozmiar'),
                                  (('batches', '-1'), 'rozmiar'),
                                  (('show', '0', '0'), 'rozmiar'),
                                  (('show', '-1'), 'poza zakresem'),
                                  (('show', '99'), 'poza zakresem'),
                                  (('show', 'abc'), 'numer partii')):
                with self.subTest(optimized=optimized, args=args):
                    self.assert_failed_unchanged(optimized, args, message)

    def test_completeness_reports_candidates_only(self):
        self.write_json(self.en, {'missing': 'Missing', 'empty': 'Empty',
                                  'spaces': 'Space', 'same': 'Ada', 'different': 'Go'})
        self.write_json(self.pl, {'empty': '', 'spaces': '  \t ', 'same': 'Ada',
                                  'different': 'Idź'})
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                original = self.pl.read_bytes(), self.review.read_bytes()
                result = self.run_tool(optimized, 'completeness')
                self.assertEqual(result.returncode, 0, result.stderr)
                for key in ('missing', 'empty', 'spaces', 'same'):
                    self.assertIn('|' + key + ' |', result.stdout)
                self.assertNotIn('|different |', result.stdout)
                self.assertIn('do ręcznej oceny: 4', result.stdout)
                self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), original)

    def test_check_and_table_keep_proposal_format(self):
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                self.write_json(self.fix, [['a', 'Witaj', 'Cześć', 'zmieniona', 'wersja użytkownika'],
                                           ['b', 'Idź', 'Rusz', 'przyjęta']])
                old_pl = self.pl.read_bytes()
                result = self.run_tool(optimized, 'check', 'docs/review-fix01.json')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.pl.read_bytes(), old_pl)
                result = self.run_tool(optimized, 'apply', 'docs/review-fix01.json')
                self.assertEqual(result.returncode, 0, result.stderr)
                result = self.run_tool(optimized, 'table')
                self.assertEqual(result.returncode, 0, result.stderr)
                rendered = self.review.read_text(encoding='utf-8')
                self.assertIn('wersja użytkownika', rendered)
                self.assertIn('**Witaj**', rendered)
                self.assertIn('**Cześć**', rendered)
                self.write_json(self.pl, {'a': 'Witaj {name}', 'b': 'Idź', 'proper': 'Ada'})
                self.review.write_text(MARKER + '\n<!-- /tabela -->\n', encoding='utf-8')

    def test_adapter_missing_required_names_is_named_in_error(self):
        adapter = self.root / 'tools/review_adapter.py'
        adapter.write_text(adapter.read_text(encoding='utf-8').replace('VOID_TAGS = ', 'NIEUZYWANE = '),
                           encoding='utf-8')
        self.assert_failed_unchanged(False, ('batches',), 'nie definiuje: VOID_TAGS')

    def test_table_after_applied_deletion_and_unknown_key(self):
        self.write_json(self.pl, {'a': 'Witaj bardzo {name}', 'b': 'Idź', 'proper': 'Ada'})
        self.write_json(self.fix, [['a', ' bardzo', '', 'przyjęta']])
        self.assertEqual(self.run_tool(False, 'apply', 'docs/review-fix01.json').returncode, 0)
        result = self.run_tool(False, 'table')
        self.assertEqual(result.returncode, 0, result.stderr)
        row = next(line for line in self.review.read_text(encoding='utf-8').splitlines() if '`a`' in line)
        # Stan sprzed poprawki: usunięty fragment, nie bieżący tekst powtórzony w obu kolumnach.
        self.assertEqual(row.split(' | ')[1], '** bardzo**')
        self.assertIn('Witaj {name}', row.split(' | ')[2])
        self.write_json(self.fix, [['nie-ma', 'x', 'y', 'przyjęta']])
        result = self.run_tool(False, 'table')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('klucze nieobecne w danych gry: nie-ma', result.stderr)
        self.assertNotIn('Traceback', result.stderr)

    def test_placeholders_compare_final_pl_with_en_in_both_cli_modes(self):
        cases = [
            ('naprawa brakującego', 'Hi {name}', 'Cześć osoba', 'osoba', '{name}', True),
            ('naprawa błędnego', 'Hi {name}', 'Cześć {wrong}', '{wrong}', '{name}', True),
            ('stary błąd pozostał', 'Hi {name}', 'Cześć {wrong}', 'Cześć', 'Hej', False),
            ('zgubiony', 'Hi {name} {name}', 'Cześć {name} {name}',
             '{name} {name}', '{name}', False),
            ('zdublowany', 'Hi {name}', 'Cześć {name}', '{name}', '{name} {name}', False),
            ('nazwane przestawione', 'Hi {first} {last}', 'Cześć {first} {last}',
             '{first} {last}', '{last} {first}', True),
            ('numerowane przestawione', 'Hi {0} {1}', 'Cześć {0} {1}',
             '{0} {1}', '{1} {0}', True),
            ('procenty bez pozycji', '%s %d', '%s %d', '%s %d', '%d %s', False),
            ('procenty pozycyjne', '%1$s %2$d', '%1$s %2$d',
             '%1$s %2$d', '%2$d %1$s', True),
            ('ucieczka procentu', '%%s %s', '%%s %s', '%%s %s', '%s %%s', True),
            ('literal nie jest placeholderem', '%%s', '%%s', '%%s', '%s', False),
            ('procent w zwykłym tekście nie jest printf', '100% artificial, 50% more',
             '100% sztucznego, 50% więcej', 'sztucznego', 'sztuczne', True),
            ('anonimowe formaty', '{:s} {:d}', '{:s} {:d}', '{:s} {:d}', '{:d} {:s}', False),
            ('gwiazdka printf', '%*s %d', '%*s %d', '%*s %d', '%d %*s', False),
            ('pozycje z gwiazdką', '%1$*3$s %2$d', '%1$*3$s %2$d',
             '%1$*3$s %2$d', '%2$d %1$*3$s', True),
            ('literal klamry', '{{name}}', '{{name}}', '{{name}}', '{name}', False),
        ]
        for optimized in (False, True):
            for label, en, pl, old, new, valid in cases:
                with self.subTest(optimized=optimized, case=label):
                    self.write_json(self.en, {'a': en})
                    self.write_json(self.pl, {'a': pl})
                    self.review.write_text(MARKER + '\n<!-- /tabela -->\n', encoding='utf-8')
                    self.set_fix('a', old, new)
                    original = self.pl.read_bytes(), self.review.read_bytes()
                    check = self.run_tool(optimized, 'check', 'docs/review-fix01.json')
                    self.assertEqual(check.returncode == 0, valid, check.stderr)
                    self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), original)
                    apply = self.run_tool(optimized, 'apply', 'docs/review-fix01.json')
                    self.assertEqual(apply.returncode == 0, valid, apply.stderr)
                    if valid:
                        self.assertEqual(json.loads(self.pl.read_text(encoding='utf-8'))['a'],
                                         pl.replace(old, new))
                    else:
                        self.assertNotIn('Traceback', apply.stderr)
                        self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), original)

    def test_tags_nesting_attributes_and_void_tags_in_both_cli_modes(self):
        cases = [
            ('naprawa domknięcia', '<b><i>Hi</i></b>', '<b><i>Cześć</b>',
             'Cześć</b>', 'Cześć</i></b>', True),
            ('skrzyżowane', '<b><i>Hi</i></b>', '<b><i>Hi</i></b>',
             '</i></b>', '</b></i>', False),
            ('zamienione domknięcie', '<b>Hi</b>', '<b>Hi</b>', '</b>', '</i>', False),
            ('brak domknięcia', '<b>Hi</b>', '<b>Hi</b>', '</b>', '', False),
            ('atrybut color', '<color=red>Hi</color>', '<color=red>Hi</color>',
             'color=red', 'color=blue', False),
            ('tagi void', '<br><sprite=1><quad size=2><img src=x><hr>Hi',
             '<br><sprite=1><quad size=2><img src=x><hr>Hi', 'Hi', 'Cześć', True),
            ('self close', '<icon id=1/>Hi', '<icon id=1/>Hi', 'Hi', 'Cześć', True),
            ('atrybut void', '<sprite=1>Hi', '<sprite=1>Hi',
             'sprite=1', 'sprite=2', False),
            ('niepełny tag', 'Hi', 'Hi', 'Hi', 'Hej <b', False),
            ('cytowany atrybut', '<link="a>b">Hi</link>', '<link="a>b">Hi</link>',
             'Hi', 'Hej', True),
            ('kolejność zagnieżdżonych kolorów',
             '<color=red><color=blue>Hi</color></color>',
             '<color=red><color=blue>Hi</color></color>',
             '<color=red><color=blue>', '<color=blue><color=red>', False),
            ('przestawione osobne fragmenty', '<b>A</b> <i>B</i>', '<b>A</b> <i>B</i>',
             '<b>A</b> <i>B</i>', '<i>B</i> <b>A</b>', True),
        ]
        for optimized in (False, True):
            for label, en, pl, old, new, valid in cases:
                with self.subTest(optimized=optimized, case=label):
                    self.write_json(self.en, {'a': en})
                    self.write_json(self.pl, {'a': pl})
                    self.review.write_text(MARKER + '\n<!-- /tabela -->\n', encoding='utf-8')
                    self.set_fix('a', old, new)
                    original = self.pl.read_bytes(), self.review.read_bytes()
                    result = self.run_tool(optimized, 'apply', 'docs/review-fix01.json')
                    self.assertEqual(result.returncode == 0, valid, result.stderr)
                    if not valid:
                        self.assertNotIn('Traceback', result.stderr)
                        self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), original)

    def test_two_repairs_in_one_batch_validate_only_final_row(self):
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                self.write_json(self.en, {'a': 'Hi {first} {last}'})
                self.write_json(self.pl, {'a': 'Hej {bad1} {bad2}'})
                self.write_json(self.fix, [['a', '{bad1}', '{first}', 'zalecana'],
                                           ['a', '{bad2}', '{last}', 'zalecana']])
                self.review.write_text(MARKER + '\n<!-- /tabela -->\n', encoding='utf-8')
                self.assertEqual(self.run_tool(optimized, 'check', 'docs/review-fix01.json').returncode, 0)
                result = self.run_tool(optimized, 'apply', 'docs/review-fix01.json')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(self.pl.read_text(encoding='utf-8'))['a'],
                                 'Hej {first} {last}')

    def test_duplicate_keys_validate_each_english_row(self):
        tool = self.import_tool()
        rows = [['same', 'Hello {first}', 'Cześć {bad}'],
                ['same', 'Hello {second}', 'Cześć {bad}']]
        with self.assertRaises(ValueError):
            tool.replace_all(rows, [('same', '{bad}', '{first}', 'zalecana', '')])
        self.assertEqual(rows[1][1], 'Hello {second}')

    def test_adapter_cannot_return_review_or_outside_or_symlink(self):
        tool = self.import_tool()
        self.set_fix('a', 'Witaj', 'Cześć')
        link = self.root / 'translation/pl/alias.json'
        try:
            link.symlink_to(self.pl)
        except OSError:
            self.skipTest('Brak uprawnien do tworzenia symlinkow')
        with tempfile.TemporaryDirectory(dir=TEST_TMP) as outside:
            external = Path(outside) / 'extra.json'
            for path in (self.review, external, link):
                with self.subTest(path=path):
                    originals = self.pl.read_bytes(), self.review.read_bytes()
                    with mock.patch.object(tool, 'render', return_value={path: b'unsafe'}):
                        with self.assertRaises(ValueError):
                            tool.cmd_apply('docs/review-fix01.json')
                    self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), originals)
                    self.assertFalse(external.exists())

    def test_render_failure_and_temp_stage_failure_leave_both_files_intact(self):
        tool = self.import_tool()
        self.set_fix('a', 'Witaj', 'Cześć')
        original = self.pl.read_bytes(), self.review.read_bytes()
        with mock.patch.object(tool, 'render', side_effect=ValueError('render failed')):
            with self.assertRaisesRegex(ValueError, 'render failed'):
                tool.cmd_apply('docs/review-fix01.json')
        self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), original)

        mkstemp = tool.tempfile.mkstemp
        for failed_stage in range(1, 5):
            calls = 0

            def fail_stage(*args, target=failed_stage, **kwargs):
                nonlocal calls
                calls += 1
                if calls == target:
                    raise OSError('stage failed')
                return mkstemp(*args, **kwargs)

            with self.subTest(stage=failed_stage), \
                    mock.patch.object(tool.tempfile, 'mkstemp', side_effect=fail_stage):
                with self.assertRaisesRegex(OSError, 'stage failed'):
                    tool.cmd_apply('docs/review-fix01.json')
            self.assertEqual((self.pl.read_bytes(), self.review.read_bytes()), original)
            self.assertFalse(list(self.root.rglob('*.new')))

    def test_successful_apply_keeps_exact_original_backups_and_marker(self):
        tool = self.import_tool()
        self.set_fix('a', 'Witaj', 'Cześć')
        originals = {p: p.read_bytes() for p in (self.pl, self.review)}
        tool.cmd_apply('docs/review-fix01.json')
        for path, data in originals.items():
            self.assert_backup(path, data)
        self.assertEqual(json.loads(self.pl.read_text(encoding='utf-8'))['a'], 'Cześć {name}')
        self.assertIn(MARKER.replace(' -->', ' nałożone -->'),
                      self.review.read_text(encoding='utf-8'))

    def test_review_replace_failure_rolls_back_pl_and_keeps_backups(self):
        tool = self.import_tool()
        self.set_fix('a', 'Witaj', 'Cześć')
        originals = {p: p.read_bytes() for p in (self.pl, self.review)}
        replace = tool.os.replace

        def fail_review(src, dst):
            if Path(dst) == self.review:
                raise OSError('REVIEW replacement failed')
            return replace(src, dst)

        with mock.patch.object(tool.os, 'replace', side_effect=fail_review):
            with self.assertRaisesRegex(OSError, 'REVIEW replacement failed'):
                tool.cmd_apply('docs/review-fix01.json')
        for path, data in originals.items():
            self.assertEqual(path.read_bytes(), data)
            self.assert_backup(path, data)

    def test_multifile_adapter_rolls_back_both_pl_files(self):
        tool = self.import_tool()
        self.set_fix('a', 'Witaj', 'Cześć')
        second = self.root / 'translation/pl/other.json'
        second.write_bytes(b'{"other": "untouched"}\r\n')
        originals = {p: p.read_bytes() for p in (self.pl, second, self.review)}
        render = tool.render

        def render_two(rows):
            return {**render(rows), second: b'{"other": "modified"}\n'}

        replace = tool.os.replace

        def fail_review(src, dst):
            if Path(dst) == self.review:
                raise OSError('REVIEW replacement failed')
            return replace(src, dst)

        with mock.patch.object(tool, 'render', side_effect=render_two), \
                mock.patch.object(tool.os, 'replace', side_effect=fail_review):
            with self.assertRaisesRegex(OSError, 'REVIEW replacement failed'):
                tool.cmd_apply('docs/review-fix01.json')
        for path, data in originals.items():
            self.assertEqual(path.read_bytes(), data)
            self.assert_backup(path, data)

    def test_keyboard_interrupt_also_rolls_back(self):
        tool = self.import_tool()
        self.set_fix('a', 'Witaj', 'Cześć')
        originals = {p: p.read_bytes() for p in (self.pl, self.review)}
        replace = tool.os.replace

        def interrupt_review(src, dst):
            if Path(dst) == self.review:
                raise KeyboardInterrupt()
            return replace(src, dst)

        with mock.patch.object(tool.os, 'replace', side_effect=interrupt_review):
            with self.assertRaises(KeyboardInterrupt):
                tool.cmd_apply('docs/review-fix01.json')
        for path, data in originals.items():
            self.assertEqual(path.read_bytes(), data)
            self.assert_backup(path, data)

    def test_failed_rollback_reports_backups_without_success_message(self):
        tool = self.import_tool()
        self.set_fix('a', 'Witaj', 'Cześć')
        originals = {p: p.read_bytes() for p in (self.pl, self.review)}
        replace = tool.os.replace
        pl_replacements = 0

        def fail_review_and_rollback(src, dst):
            nonlocal pl_replacements
            if Path(dst) == self.review:
                raise OSError('REVIEW replacement failed')
            if Path(dst) == self.pl:
                pl_replacements += 1
                if pl_replacements == 2:
                    raise OSError('rollback failed')
            return replace(src, dst)

        with mock.patch.object(tool.os, 'replace', side_effect=fail_review_and_rollback):
            with mock.patch('sys.stdout') as stdout:
                with self.assertRaises(RuntimeError) as caught:
                    tool.cmd_apply('docs/review-fix01.json')
        self.assertNotIn('zmieniono wierszy', str(stdout.method_calls))
        self.assertIn('rollback', str(caught.exception).lower())
        for path, data in originals.items():
            copy = self.assert_backup(path, data)
            self.assertIn(str(copy), str(caught.exception))


ARCHIVER = SCRIPT.parent / 'archiwizuj_review.py'


class ArchiveReviewTest(unittest.TestCase):
    """archiwizuj_review.py przenosi tylko zamknięte rundy i nie psuje table/apply."""

    def setUp(self):
        TEST_TMP.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=TEST_TMP)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for directory in ('tools', 'docs', 'translation/en', 'translation/pl'):
            (self.root / directory).mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.root / 'tools/review_tools.py')
        shutil.copyfile(ADAPTER, self.root / 'tools/review_adapter.py')
        shutil.copyfile(ARCHIVER, self.root / 'tools/archiwizuj_review.py')
        ReviewToolsTest.write_json(self.root / 'translation/en/strings.json', {'a': 'Go', 'b': 'Stop', 'c': 'Run'})
        ReviewToolsTest.write_json(self.root / 'translation/pl/strings.json', {'a': 'Idź', 'b': 'Stój', 'c': 'Biec'})
        for number, row in ((1, ['a', 'Idź', 'Idź!', 'zalecana', 'ton']),
                            (2, ['b', 'Stój', 'Stój!', 'zalecana', 'ton']),
                            (3, ['c', 'Biec', 'Biegnij', 'do decyzji', 'tryb']),
                            (4, ['b', 'Stój', 'Stop', 'odrzucona', 'kalka'])):
            ReviewToolsTest.write_json(self.root / f'docs/review-fix{number:02d}.json', [row])
        self.review = self.root / 'docs/REVIEW.md'
        self.review.write_text(
            '# Przegląd EN↔PL\n\n## Stan\n\nRunda 3 otwarta.\n\n'
            '<!-- tabela: docs/review-fix04.json nałożone -->\n<!-- /tabela -->\n\n## Wnioski z review\n\n- kalki\n\n'
            '## Partia 1\n\n<!-- tabela: docs/review-fix01.json nałożone -->\n<!-- /tabela -->\n\n'
            '### Uwagi\n\nnotatka partii 1\n\n'
            '## Partia 2\n\n<!-- tabela: docs/review-fix02.json nałożone -->\n<!-- /tabela -->\n\n'
            '## Partia 3\n\n<!-- tabela: docs/review-fix03.json -->\n<!-- /tabela -->\n',
            encoding='utf-8')

    def tool(self, *args):
        env = dict(os.environ, TMPDIR=str(TEST_TMP), PYTHONDONTWRITEBYTECODE='1')
        return subprocess.run([sys.executable, '-B', *args], capture_output=True, text=True,
                              encoding='utf-8', env=env, cwd=self.root, check=False)

    def open_table(self):
        text = self.review.read_text(encoding='utf-8')
        start = text.index('<!-- tabela: docs/review-fix03.json -->')
        return text[start:text.index('<!-- /tabela -->', start)]

    def test_preview_writes_nothing(self):
        before = self.review.read_bytes()
        result = self.tool('tools/archiwizuj_review.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('sekcji do archiwum: 3', result.stdout)
        self.assertEqual(self.review.read_bytes(), before)
        self.assertFalse((self.root / 'docs/archiwum').exists())

    def test_moves_closed_rounds_and_keeps_open_table(self):
        self.assertEqual(self.tool('tools/review_tools.py', 'table').returncode, 0)
        open_before = self.open_table()
        result = self.tool('tools/archiwizuj_review.py', '--wykonaj', '--data', '2026-11-22')
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.review.read_text(encoding='utf-8')
        archive = (self.root / 'docs/archiwum/REVIEW-2026-11-22.md').read_text(encoding='utf-8')
        for kept in ('## Stan', '## Wnioski z review', '## Partia 3', '## Archiwum review',
                     '`docs/review-fix05.json`', 'Tabela `docs/review-fix04.json` (nałożona)'):
            self.assertIn(kept, text)
        for moved in ('## Partia 1', 'notatka partii 1', '## Partia 2'):
            self.assertNotIn(moved, text)
            self.assertIn(moved, archive)
        self.assertIn('docs/archiwum/review/review-fix01.json nałożone', archive)
        self.assertIn('docs/archiwum/review/review-fix04.json nałożone', archive)
        self.assertNotIn('nałożone -->', text)  # w REVIEW.md zostają tylko otwarte tabele
        self.assertTrue((self.root / 'docs/archiwum/review/review-fix02.json').is_file())
        self.assertFalse((self.root / 'docs/review-fix01.json').exists())
        self.assertTrue((self.root / 'docs/review-fix03.json').is_file())
        table = self.tool('tools/review_tools.py', 'table')
        self.assertEqual(table.returncode, 0, table.stderr)
        self.assertEqual(self.open_table(), open_before)

    def test_second_run_extends_index(self):
        self.tool('tools/archiwizuj_review.py', '--wykonaj', '--data', '2026-11-22')
        text = self.review.read_text(encoding='utf-8')
        text = text.replace('<!-- tabela: docs/review-fix03.json -->',
                            '<!-- tabela: docs/review-fix03.json nałożone -->')
        self.review.write_text(text, encoding='utf-8')
        result = self.tool('tools/archiwizuj_review.py', '--wykonaj', '--data', '2026-11-23')
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.review.read_text(encoding='utf-8')
        self.assertEqual(text.count('## Archiwum review'), 1)
        self.assertIn('REVIEW-2026-11-22.md', text)
        self.assertIn('REVIEW-2026-11-23.md', text)
        self.assertNotIn('## Partia 3', text)


if __name__ == '__main__':
    unittest.main()
