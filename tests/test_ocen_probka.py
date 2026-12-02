"""Próbka do ocen-spolszczenie-smart: powtarzalna, przekrojowa, bez nieprzetłumaczonych wierszy."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / '.agents/skills/ocen-spolszczenie-smart/templates/probka.py'

ADAPTER = '''
def load():
    rows = []
    for i in range(600):
        if i % 50 == 0:
            rows.append([f"ui_{i}", "Options", "Opcje"])
        elif i % 7 == 0:
            rows.append([f"skip_{i}", "Same text", "Same text"])          # PL == EN - pominąć
        else:
            who = "AVA" if i % 3 == 0 else "BOB"
            rows.append([f"DIAL_{i // 20:03d}_{who}_L{i}", f"{who} says line {i} to you.",
                         f"{who} mówi zdanie {i} do ciebie."])
    return rows
'''


class ProbkaTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'tools').mkdir()
        (self.root / 'tools/review_tools.py').write_text(ADAPTER, encoding='utf-8')
        (self.root / 'glossary.md').write_text(
            '| Termin | Tłumaczenie |\n|---|---|\n| Ava | Ava |\n| Bob | Bob |\n', encoding='utf-8')

    def run_sample(self, name, seed='2026-11-22'):
        out = self.root / name
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), '--adapter', 'tools/review_tools.py',
                                 '--glosariusz', 'glossary.md', '--postac', 'AVA', '--postac', 'BOB',
                                 '--ziarno', seed, '-o', str(out)],
                                cwd=self.root, capture_output=True, text=True, encoding='utf-8', timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        with out.open(encoding='utf-8') as f:
            return list(csv.DictReader(f, delimiter='\t'))

    def test_sample_is_repeatable_and_cross_sectional(self):
        first, again = self.run_sample('a.tsv'), self.run_sample('b.tsv')
        self.assertEqual(first, again)
        self.assertNotEqual(first, self.run_sample('c.tsv', seed='inna-data'))
        self.assertGreaterEqual(len(first), 150)
        self.assertEqual({r['część gry'] for r in first}, {'początek', 'środek', 'koniec'})
        groups = {r['grupa'] for r in first}
        for group in ('interfejs', 'sceny', 'postacie'):
            self.assertIn(group, groups)
        self.assertFalse([r for r in first if r['EN'] == r['PL']])
        speakers = {r['EN'].split()[0] for r in first if r['grupa'] == 'postacie'}
        self.assertEqual(speakers, {'AVA', 'BOB'})

    def test_dialog_as_long_as_one_scene_still_gives_scene_group(self):
        # 11 wierszy = dokładnie jedno okno sceny przy domyślnym --n 200; dawniej range() go pomijał.
        (self.root / 'tools/review_tools.py').write_text(
            'def load():\n    return [[f"DIAL_{i}", f"Ava says line {i} to you.", f"Ava mówi zdanie {i} do ciebie."]'
            ' for i in range(11)]\n', encoding='utf-8')
        self.assertIn('sceny', {r['grupa'] for r in self.run_sample('s.tsv')})

    def test_missing_adapter_gives_clear_error(self):
        (self.root / 'tools/review_tools.py').write_text(
            'load = None\nADAPTER_ERROR = "brak tools/review_adapter.py (test)"\n', encoding='utf-8')
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), '-o', str(self.root / 'x.tsv')],
                                cwd=self.root, capture_output=True, text=True, encoding='utf-8', timeout=60)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('brak tools/review_adapter.py (test)', result.stderr)
        self.assertNotIn('Traceback', result.stderr)

    def test_glossary_names_ignores_markdown_table_headers(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('probka', SCRIPT)
        probka = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(probka)
        names = probka.glossary_names(self.root / 'glossary.md')
        self.assertNotIn('Termin', names)
        self.assertEqual(set(names), {'Ava', 'Bob'})


if __name__ == '__main__':
    unittest.main()
