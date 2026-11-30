"""Spójność bazy lekcji: indeks przypadków, glosariusze serii, linki z notesów silników."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENGINES = ROOT / '.agents/skills/game-recon/references/engines'
CASES = ENGINES / 'cases'
GLOSSARIES = ROOT / '.agents/skills/glossary/references'
NOT_CASES = {'FORMAT.md', 'INDEX.md'}


def index_rows():
    rows = []
    for line in (CASES / 'INDEX.md').read_text(encoding='utf-8').splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) == 8 and cells[0].startswith('`') and cells[0].endswith('.md`'):
            rows.append(cells)
    return rows


class LessonsIndexTests(unittest.TestCase):
    def test_every_case_has_exactly_one_index_row(self):
        files = {p.name for p in CASES.glob('*.md')} - NOT_CASES
        names = [row[0].strip('`') for row in index_rows()]
        self.assertEqual(len(names), len(set(names)), 'Duplikat w INDEX.md')
        self.assertEqual(set(names), files)

    def test_glossary_links_exist(self):
        for row in index_rows():
            glossary = row[6]
            if glossary in ('—', '-', ''):
                continue
            with self.subTest(case=row[0]):
                self.assertTrue((GLOSSARIES / glossary.strip('`')).is_file(), glossary)

    def test_glossary_paths_in_cases_exist(self):
        for case in CASES.glob('*.md'):
            if case.name in NOT_CASES:
                continue
            for rel in re.findall(r'`(\.\./\.\./\.\./\.\./glossary/references/[^`]+\.md)`', case.read_text(encoding='utf-8')):
                with self.subTest(case=case.name):
                    self.assertTrue((case.parent / rel).resolve().is_file(), rel)

    def test_every_case_is_linked_from_an_engine_note(self):
        notes = ''.join(p.read_text(encoding='utf-8') for p in ENGINES.glob('*.md'))
        for name in {p.name for p in CASES.glob('*.md')} - NOT_CASES:
            with self.subTest(case=name):
                self.assertIn(f'cases/{name}', notes)

    def test_series_are_written_one_way_so_sequels_find_each_other(self):
        """Seria w kolumnie „Studio / seria” to zawsze `/ seria <Nazwa>`, a ta sama seria ma jedną pisownię."""
        spellings = {}
        for row in index_rows():
            studio = row[2]
            if 'seria' not in studio.casefold():
                continue
            with self.subTest(case=row[0]):
                match = re.search(r'(?:^|/ )seria ([^;(]+?)\s*(?:\((?:cz\. \d+|demo)\))?\s*(?:;|$)', studio)
                self.assertIsNotNone(match, f'zapis serii poza konwencją „<studio> / seria <Nazwa>”: {studio}')
                name = match.group(1).strip()
                spellings.setdefault(name.casefold(), set()).add(name)
        for variants in spellings.values():
            self.assertEqual(len(variants), 1, f'różna pisownia tej samej serii: {sorted(variants)}')

    def test_untitled_cases_have_no_studio_or_glossary(self):
        for row in index_rows():
            if row[0].startswith('`gra-'):
                with self.subTest(case=row[0]):
                    self.assertTrue(row[1].startswith('Gra '))
                    self.assertEqual(row[2], '—')
                    self.assertEqual(row[6], '—')

    def test_skills_point_to_index(self):
        for skill in ('game-recon', 'glossary', 'fontpl-v2', 'deprecated-fontpl', 'spolszcz-lekcje'):
            with self.subTest(skill=skill):
                self.assertIn('INDEX.md', (ROOT / f'.agents/skills/{skill}/SKILL.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
