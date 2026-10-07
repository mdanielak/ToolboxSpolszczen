#!/usr/bin/env python3
"""Narzędzia przeglądu EN↔PL. Szablon toolboxa ProjektSpolszczenAI (skill review-text).

Skopiuj do <projekt>/tools/review_tools.py i dopasuj sekcję ADAPTER do natywnego
formatu gry. Reszta skryptu nie zna formatu gry.

  review_tools.py batches [ROZMIAR]     liczba partii (tylko wiersze PL != EN)
  review_tools.py show NR [ROZMIAR]     wypisz partię NR: klucz, EN, PL
  review_tools.py check PLIK.json       sprawdź propozycje bez zapisu
  review_tools.py apply PLIK.json       nałóż propozycje o ocenie zalecana/przyjęta/zmieniona
  review_tools.py table                 wypełnij tabele w docs/REVIEW.md i podaj liczniki

Plik propozycji (docs/review-fixNN.json) to lista JSON:
  [klucz, "stary fragment", "nowy fragment", ocena, "powód (opcjonalnie)"]
Ocena: zalecana | do decyzji | przyjęta | odrzucona | zmieniona.
Fragment musi wystąpić dokładnie raz w każdym wierszu o tym kluczu.
Tabela: <!-- tabela: docs/review-fixNN.json --> ... <!-- /tabela -->;
apply dopisuje do znacznika słowo „nałożone”.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / 'docs/REVIEW.md'

# --- ADAPTER: dopasuj do projektu -------------------------------------------
EN = ROOT / 'translation/en/strings.json'
PL = ROOT / 'translation/pl/strings.json'


def load():
    """Zwróć listę wierszy [klucz, EN, PL] w kolejności pliku. Klucz może się powtarzać."""
    en = json.loads(EN.read_text(encoding='utf-8'))
    pl = json.loads(PL.read_text(encoding='utf-8'))
    return [[k, en[k], pl.get(k, '')] for k in en]


def save(rows):
    """Zapisz PL z wierszy w natywnym formacie; zachowaj kolejność, kodowanie i końce linii."""
    pl = json.loads(PL.read_text(encoding='utf-8'))
    for k, _, text in rows:
        pl[k] = text
    PL.write_text(json.dumps(pl, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


# Placeholdery, tagi i sekwencje, których poprawka nie może zmienić (dopasuj do gry).
TOKENS = re.compile(r'\{[^{}]*\}|%[-+ 0-9.]*[sdifx]|<[^<>]+>|\\[nrt]|\[[^\[\]]+\]')
# --- /ADAPTER ---------------------------------------------------------------

GRADES = ('zalecana', 'do decyzji', 'przyjęta', 'odrzucona', 'zmieniona')
APPLIED = {'zalecana', 'przyjęta', 'zmieniona'}
MARK = re.compile(r'<!-- tabela: (\S+)( nałożone)? -->')


def proposals(path):
    items = json.loads((ROOT / path).read_text(encoding='utf-8'))
    for item in items:
        assert len(item) in (4, 5) and item[3] in GRADES, ('zły wpis', item)
    return [(k, old, new, grade, (rest[0] if rest else '')) for k, old, new, grade, *rest in items]


def batch_rows(rows, size):
    todo = [i for i, (_, en, pl) in enumerate(rows) if pl and pl != en]
    return [todo[n:n + size] for n in range(0, len(todo), size)]


def cmd_batches(size=100):
    parts = batch_rows(load(), int(size))
    print('partie:', len(parts), 'wierszy:', sum(map(len, parts)))


def cmd_show(nr, size=100):
    rows = load()
    for i in batch_rows(rows, int(size))[int(nr)]:
        k, en, pl = rows[i]
        print(f'{i}|{k}\n E {en}\n P {pl}')


def replace_all(rows, items):
    """Nałóż wpisy na wiersze w pamięci; błąd przerywa przed zapisem."""
    changed = 0
    for k, old, new, grade, _ in items:
        hits = [r for r in rows if r[0] == k]
        assert hits, ('brak klucza', k)
        for r in hits:
            assert r[2].count(old) == 1, ('fragment nie występuje dokładnie raz', k, old, r[2])
            before = sorted(TOKENS.findall(r[2]))
            r[2] = r[2].replace(old, new)
            assert sorted(TOKENS.findall(r[2])) == before, ('zmienione placeholdery/tagi', k, r[2])
            changed += 1
    return changed


def cmd_check(path):
    items = proposals(path)
    replace_all(load(), items)
    print('poprawne propozycje:', len(items))


def cmd_apply(path):
    text = REVIEW.read_text(encoding='utf-8')
    assert f'<!-- tabela: {path} -->' in text, ('brak tabeli lub już nałożone', path)
    items = proposals(path)
    waiting = [i[0] for i in items if i[3] == 'do decyzji']
    rows = load()
    changed = replace_all(rows, [i for i in items if i[3] in APPLIED])
    save(rows)
    REVIEW.write_text(text.replace(f'<!-- tabela: {path} -->', f'<!-- tabela: {path} nałożone -->'),
                      encoding='utf-8')
    print('zmieniono wierszy:', changed, '| bez decyzji, pominięte:', waiting)


B0, B1 = '\x01', '\x02'  # znaczniki pogrubienia, zamieniane na ** po escapowaniu


def mark(s, frag):
    return s.replace(frag, B0 + frag + B1, 1) if frag and frag in s else s


def cell(s):
    s = s.replace('|', '\\|').replace('\r', '').replace('\n', '<br>').strip()
    return s.replace(B0, '**').replace(B1, '**').replace('****', '') or '∅'


def grade_cell(grade, why):
    g = '**zalecana**' if grade == 'zalecana' else grade
    return g + (f'<br><sub>{cell(why)}</sub>' if why else '')


def cmd_table():
    rows = load()
    en, cur = {}, {}
    for k, e, p in rows:
        en.setdefault(k, e)
        cur.setdefault(k, p)
    text = REVIEW.read_text(encoding='utf-8')
    marks = MARK.findall(text)
    out = {}
    # Nałożone pliki: odtwarzaj stan sprzed poprawki od najnowszego wstecz.
    state = dict(cur)
    for name in reversed([n for n, done in marks if done]):
        res = []
        for k, old, new, grade, why in reversed(proposals(name)):
            after = state[k]
            if grade in APPLIED and after.count(new) == 1:
                before = after.replace(new, old, 1)
                state[k] = before
            else:  # nienałożona: pokaż propozycję względem ówczesnego tekstu
                before, after = after, after.replace(old, new, 1)
            res.append((k, mark(before, old), mark(after, new), grade, why))
        out[name] = res[::-1]
    # Oczekujące pliki: propozycje względem bieżącego PL.
    for name in [n for n, done in marks if not done]:
        out[name] = [(k, mark(cur[k], old), mark(cur[k].replace(old, new, 1), new), grade, why)
                     for k, old, new, grade, why in proposals(name)]

    def table(name):
        lines = ['| Oryginał | Jest aktualnie | Propozycja | Ocena |', '|---|---|---|---|']
        lines += [f'| <sub>`{k}`</sub><br>{cell(en[k])} | {cell(b)} | {cell(a)} | {grade_cell(g, w)} |'
                  for k, b, a, g, w in out[name]]
        return '\n'.join(lines)

    text = re.sub(r'(<!-- tabela: (\S+)(?: nałożone)? -->\n).*?(<!-- /tabela -->)',
                  lambda m: m.group(1) + table(m.group(2)) + '\n' + m.group(3), text, flags=re.S)
    REVIEW.write_text(text, encoding='utf-8')
    for name, done in marks:
        counts = {g: sum(r[3] == g for r in out[name]) for g in GRADES}
        print(name, 'nałożone' if done else 'propozycje', {g: n for g, n in counts.items() if n})


if __name__ == '__main__':
    commands = {'batches': cmd_batches, 'show': cmd_show, 'check': cmd_check,
                'apply': cmd_apply, 'table': cmd_table}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]](*sys.argv[2:])
