"""Adapter formatu gry dla tools/review_tools.py. Szablon toolboxa ToolboxSpolszczen.

Skopiuj do <projekt>/tools/review_adapter.py i dopasuj do natywnego formatu gry.
To jedyny plik review pisany pod grę; tools/review_tools.py jest wspólny i podmienia
się go w całości z szablonu przy aktualizacji toolboxa.

Wymagane nazwy: load(), render(rows), PRINTF, TOKENS, TAG_START, TAG, VOID_TAGS.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# --- ADAPTER: dopasuj do projektu -------------------------------------------
EN = ROOT / 'translation/en/strings.json'
PL = ROOT / 'translation/pl/strings.json'


def read_strings(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'zduplikowany klucz JSON: {key}')
            result[key] = value
        return result
    result = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)
    if not isinstance(result, dict):
        raise ValueError(f'oczekiwano obiektu JSON: {path}')
    return result


def load():
    """Zwróć listę wierszy [klucz, EN, PL] w kolejności pliku. Klucz może się powtarzać."""
    en = read_strings(EN)
    pl = read_strings(PL)
    extra = pl.keys() - en.keys()
    if extra:
        raise ValueError(f'klucze PL nieobecne w EN: {len(extra)}; przykład: {min(extra)}')
    return [[k, en[k], pl.get(k, '')] for k in en]


def render(rows):
    """Zwróć {ścieżka: bajty} WSZYSTKICH plików PL, bez zapisu na dysk.

    Zachowaj natywny format, kolejność, kodowanie i końce linii. Zapis wykonuje
    write_files() razem z REVIEW. Nie przenoś tu dawnego save() zapisującego pliki.
    """
    pl = read_strings(PL)
    for k, _, text in rows:
        pl[k] = text
    return {PL: (json.dumps(pl, ensure_ascii=False, indent=2) + '\n').encode('utf-8')}


# Dopasuj składnię do gry. Nazwane/numerowane argumenty mogą zmieniać kolejność,
# anonimowe printf (%s, %d, gwiazdki bez numeru) i format ({}, {:d}) — nie.
PRINTF = re.compile(
    r"%(?:(?P<position>[1-9]\d*)\$)?[-+#0']*"
    r'(?:\d+|\*(?:[1-9]\d*\$)?)?(?:\.(?:\d+|\*(?:[1-9]\d*\$)?))?'
    r'(?:hh|ll|[hlLjzt])?[diouxXeEfFgGaAcspn]')
TOKENS = re.compile(r'%%|\{\{|\}\}|\{[^{}]*\}|' + PRINTF.pattern + r'|\\[nrt]|\[[^\[\]]+\]')
TAG_START = re.compile(r'</?[A-Za-z]')
TAG = re.compile(r'''<(?P<close>/)?(?P<name>[A-Za-z][\w:.-]*)(?P<attrs>(?:[^<>"']|"[^"]*"|'[^']*')*)>''')
VOID_TAGS = {'br', 'sprite', 'quad', 'img', 'hr'}
# --- /ADAPTER ---------------------------------------------------------------
