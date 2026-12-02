#!/usr/bin/env python3
"""Narzędzia przeglądu EN↔PL. Szablon toolboxa ToolboxSpolszczen (skill spolszcz-review).

Skopiuj do <projekt>/tools/review_tools.py razem z review_adapter.py i dopasuj tylko
adapter do natywnego formatu gry. Ten plik nie zna formatu gry i nie edytuje się go w projekcie.

  review_tools.py migruj STARY.py       wydziel sekcję ADAPTER starej kopii do tools/review_adapter.py
  review_tools.py rozmiar [ADAPTER.py]  objętość tekstu EN (wpisy, słowa, znaki) i tryb tłumaczenia
  review_tools.py batches [ROZMIAR]     liczba partii (tylko wiersze PL != EN)
  review_tools.py show NR [ROZMIAR]     wypisz partię NR: klucz, EN, PL
  review_tools.py completeness         pokaż puste PL i PL == EN do ręcznej oceny
  review_tools.py validate [LIMIT]     sprawdź cały zakres; liczniki i maks. LIMIT błędów (20)
  review_tools.py validate LIMIT OD DO sprawdź tylko partię od ID do ID (włącznie)
  review_tools.py check PLIK.json       sprawdź propozycje bez zapisu
  review_tools.py apply PLIK.json       nałóż rozstrzygniętą partię (bez „do decyzji”)
  review_tools.py table                 wypełnij tabele w docs/REVIEW.md i podaj liczniki

Plik propozycji (docs/review-fixNN.json) to lista JSON:
  [klucz, "stary fragment", "nowy fragment", ocena, "powód (opcjonalnie)"]
Ocena: zalecana | do decyzji | przyjęta | odrzucona | zmieniona.
Fragment musi wystąpić dokładnie raz w każdym wierszu o tym kluczu.
Tabela: <!-- tabela: docs/review-fixNN.json --> ... <!-- /tabela -->;
apply dopisuje do znacznika słowo „nałożone”. Walidacja dotyczy końcowego PL wobec EN.
Adapter render() zwraca {ścieżka: bajty}, nigdy nie zapisuje sam. Zapis przygotowuje
wszystkie pliki i kopie .<nazwa>.review-*.bak przed podmianą; błędy wywołują cofnięcie.
Kopie pozostają obok plików. Po niepełnym cofnięciu/SIGKILL/zaniku zasilania sprawdź
cały zestaw PL i REVIEW przed wznowieniem; nie jest to transakcja odporna na awarię OS.
"""
import importlib.util
import json
import os
import re
import stat
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / 'docs/REVIEW.md'

# Adapter formatu gry jest w tools/review_adapter.py (szablon obok tego pliku).
# Ten plik jest wspólny dla wszystkich gier: aktualizuj go, podmieniając w całości z szablonu.
ADAPTER = Path(__file__).resolve().parent / 'review_adapter.py'


def load_adapter(path):
    """Wczytaj adapter po ścieżce, nie po nazwie: kilka projektów w jednym procesie nie dzieli go w sys.modules."""
    path = Path(path).resolve()
    sys.path.insert(0, str(path.parent))  # adapter może importować pomocnicze moduły z tools/
    spec = importlib.util.spec_from_file_location(f'review_adapter_{abs(hash(str(path)))}', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ADAPTER_NAMES = ('load', 'render', 'PRINTF', 'TOKENS', 'TAG_START', 'TAG', 'VOID_TAGS')
load = render = None
ADAPTER_ERROR = ('brak tools/review_adapter.py. Nowy projekt: skopiuj szablon review_adapter.py. '
                 'Stara kopia z sekcją ADAPTER: zachowaj ją jako tools/review_tools_stary.py i uruchom '
                 '`review_tools.py migruj tools/review_tools_stary.py`.')
if ADAPTER.exists():
    _adapter = load_adapter(ADAPTER)
    _missing = [name for name in ADAPTER_NAMES if not hasattr(_adapter, name)]
    if _missing:  # load zostaje None: komendy i probka.py zgłoszą ten błąd zamiast AttributeError
        ADAPTER_ERROR = f'{ADAPTER} nie definiuje: {", ".join(_missing)} (wzór: szablon review_adapter.py)'
    else:
        load, render = _adapter.load, _adapter.render
        PRINTF, TOKENS, TAG_START, TAG, VOID_TAGS = (
            _adapter.PRINTF, _adapter.TOKENS, _adapter.TAG_START, _adapter.TAG, _adapter.VOID_TAGS)

GRADES = ('zalecana', 'do decyzji', 'przyjęta', 'odrzucona', 'zmieniona')
APPLIED = {'zalecana', 'przyjęta', 'zmieniona'}
MARK = re.compile(r'<!-- tabela: (\S+)( nałożone)? -->')


def proposals(path):
    items = json.loads((ROOT / path).read_text(encoding='utf-8'))
    if not isinstance(items, list):
        raise ValueError('propozycje muszą być listą wpisów')
    for nr, item in enumerate(items, 1):
        if (not isinstance(item, list) or len(item) not in (4, 5)
                or not isinstance(item[0], str) or not item[0]
                or not isinstance(item[1], str) or not item[1]
                or not isinstance(item[2], str)
                or not isinstance(item[3], str) or item[3] not in GRADES
                or (len(item) == 5 and not isinstance(item[4], str))):
            raise ValueError(f'zły wpis propozycji nr {nr}: oczekiwano '
                             '[klucz, niepusty stary fragment, nowy fragment, ocena, opcjonalny powód]')
    return [(k, old, new, grade, (rest[0] if rest else '')) for k, old, new, grade, *rest in items]


def batch_rows(rows, size):
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        raise ValueError('rozmiar partii musi być dodatnią liczbą całkowitą')
    todo = [i for i, (_, en, pl) in enumerate(rows) if pl and pl != en]
    return [todo[n:n + size] for n in range(0, len(todo), size)]


def positive_size(size):
    try:
        value = int(size)
    except (TypeError, ValueError):
        raise ValueError('rozmiar partii musi być dodatnią liczbą całkowitą') from None
    if value <= 0:
        raise ValueError('rozmiar partii musi być dodatnią liczbą całkowitą')
    return value


LARGE_GAME_WORDS = 100_000  # powyżej: tryb dużej gry (skill translate)
PORTION_WORDS = 40_000      # porcja, gdy gra nie ma rozdziałów/aktów


def thousands(n):
    return f'{n:,}'.replace(',', ' ')


def plural_portions(n):
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f'{n} porcje'
    return f'{n} porcja' if n == 1 else f'{n} porcji'


def cmd_size(adapter=None):
    """Policz cały tekst EN niezależnie od stanu PL, więc działa też przed tłumaczeniem.

    ADAPTER (opcjonalnie): dowolny plik z load(), także stara kopia review_tools.py sprzed podziału.
    """
    rows = load_adapter(adapter).load() if adapter else load()
    texts = [en for _, en, _ in rows if en and en.strip()]
    words = sum(len(en.split()) for en in texts)
    print('wpisy:', len(texts), 'słowa EN:', words, 'znaki EN:', sum(map(len, texts)))
    if words > LARGE_GAME_WORDS:
        portions = -(-words // PORTION_WORDS)
        print(f'tryb: duża gra, ok. {plural_portions(portions)} po ~{thousands(PORTION_WORDS)} słów'
              ' (lub rozdziały/akty)')
    else:
        print(f'tryb: zwykły (≤ {thousands(LARGE_GAME_WORDS)} słów EN)')


def cmd_batches(size=100):
    parts = batch_rows(load(), positive_size(size))
    print('partie:', len(parts), 'wierszy:', sum(map(len, parts)))


def cmd_show(nr, size=100):
    size = positive_size(size)
    try:
        index = int(nr)
    except (TypeError, ValueError):
        raise ValueError('numer partii musi być nieujemną liczbą całkowitą') from None
    rows = load()
    parts = batch_rows(rows, size)
    if index < 0 or index >= len(parts):
        raise ValueError(f'numer partii poza zakresem: {nr} (partii: {len(parts)})')
    for i in parts[index]:
        k, en, pl = rows[i]
        print(f'{i}|{k}\n E {en}\n P {pl}')


def cmd_completeness():
    """Kandydaci do ręcznej oceny; identyczne EN/PL mogą być nazwami własnymi."""
    counts = {'puste PL': 0, 'PL == EN': 0}
    for nr, (key, en, pl) in enumerate(load()):
        if not isinstance(pl, str):
            raise ValueError(f'PL musi być tekstem w wierszu {nr}: {key}')
        reason = 'puste PL' if not pl.strip() else 'PL == EN' if pl == en else None
        if reason:
            counts[reason] += 1
            print(f'{nr}|{key} | {reason} | EN: {en!r} | PL: {pl!r}')
    print('do ręcznej oceny:', sum(counts.values()), '|', counts)


def token_signature(text):
    tokens = [m.group(0) for m in TOKENS.finditer(text)]
    ordered = []
    for token in tokens:
        printf = PRINTF.fullmatch(token)
        anonymous = (token.startswith('{') and token.endswith('}')
                     and token[1:-1].split(':', 1)[0].split('!', 1)[0] == '')
        if anonymous or (printf and (not printf['position']
                                      or re.search(r'\*(?![1-9]\d*\$)', token))):
            ordered.append(token)
    return Counter(tokens), ordered


def tag_signature(text):
    """Liczebność/atrybuty oraz poprawne domknięcia; nie parser dowolnego silnika."""
    tags, stack, cursor = Counter(), [], 0
    while start := TAG_START.search(text, cursor):
        tag = TAG.match(text, start.start())
        if not tag:
            raise ValueError(f'niepoprawny tag przy: {text[start.start():start.start() + 60]!r}')
        cursor = tag.end()
        name, attrs = tag['name'], tag['attrs'].strip()
        # Kontekst rodziców zachowuje także znaczenie zagnieżdżonych atrybutów,
        # np. koloru wewnątrz koloru. Kolejność osobnych fragmentów może się zmienić.
        tags[(tag.group(0), tuple(stack))] += 1
        if tag['close']:
            if attrs or not stack or stack.pop()[0] != name:
                raise ValueError(f'niepoprawne zagnieżdżenie/domknięcie tagów: {tag.group(0)}')
        elif name not in VOID_TAGS and not attrs.endswith('/'):
            stack.append((name, tag.group(0)))
    if stack:
        raise ValueError(f'niedomknięte tagi: {stack}')
    return tags


def validate_text(en, pl):
    if not isinstance(en, str) or not isinstance(pl, str):
        raise ValueError('EN i PL muszą być tekstem')
    if token_signature(en) != token_signature(pl):
        raise ValueError('placeholdery/sekwencje niezgodne z EN (liczba lub kolejność argumentów)')
    if tag_signature(en) != tag_signature(pl):
        raise ValueError('tagi/atrybuty niezgodne z EN')


def cmd_validate(limit=20, start=None, end=None):
    """Validate all adapter rows without emitting the translation or changing files."""
    limit = positive_size(limit)
    rows = load()
    if start is not None or end is not None:
        if start is None or end is None:
            raise ValueError('podaj oba graniczne ID partii')
        bounds = []
        for key in (start, end):
            positions = [index for index, row in enumerate(rows) if row[0] == key]
            if len(positions) != 1:
                raise ValueError(f'brak lub niejednoznaczne graniczne ID: {key}')
            bounds.append(positions[0])
        if bounds[0] > bounds[1]:
            raise ValueError('odwrocony zakres ID')
        rows = rows[bounds[0]:bounds[1] + 1]
    errors, equal, empty = [], 0, 0
    for key, en, pl in rows:
        if isinstance(en, str) and isinstance(pl, str):
            equal += en == pl
            empty += bool(en.strip()) and not pl.strip()
        try:
            validate_text(en, pl)
            if en.strip() and not pl.strip():
                raise ValueError('puste PL przy niepustym EN')
        except ValueError as error:
            errors.append((key, str(error)))
    print(f'wiersze={len(rows)}; puste_PL={empty}; PL==EN={equal}; błędy={len(errors)}')
    for key, reason in errors[:limit]:
        print(f'{key}: {reason}')
    if len(errors) > limit:
        print(f'pominięte_błędy={len(errors) - limit}; zwiększ LIMIT lub sprawdź zakres ID')
    if errors:
        raise ValueError(f'walidacja: {len(errors)} błędów')


def replace_all(rows, items):
    """Nałóż całą partię w pamięci, potem sprawdź każdy zmieniony wiersz wobec EN."""
    changed, touched = 0, set()
    for k, old, new, _grade, _ in items:
        hits = [i for i, r in enumerate(rows) if r[0] == k]
        if not hits:
            raise ValueError(f'brak klucza: {k}')
        for i in hits:
            r = rows[i]
            if not isinstance(r[2], str) or r[2].count(old) != 1:
                raise ValueError(f'fragment nie występuje dokładnie raz: klucz {k}, fragment {old!r}, PL {r[2]!r}')
            r[2] = r[2].replace(old, new)
            touched.add(i)
            changed += 1
    for i in sorted(touched):
        k, en, pl = rows[i]
        try:
            validate_text(en, pl)
        except ValueError as error:
            raise ValueError(f'{error}; klucz {k}, wystąpienie {i}, PL {pl!r}') from None
    return changed


def cmd_check(path):
    items = proposals(path)
    replace_all(load(), items)
    print('poprawne propozycje:', len(items))


def stage_file(path, data, mode, suffix):
    """Plik obok celu: podmiana nie przekracza granicy systemu plików."""
    fd, name = tempfile.mkstemp(prefix=f'.{path.name}.review-', suffix=suffix, dir=path.parent)
    staged = Path(name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        staged.chmod(mode)
        return staged
    except BaseException:
        staged.unlink(missing_ok=True)
        raise


def write_files(outputs):
    """Przygotuj wszystkie wyniki i trwałe kopie, potem podmień; cofnij przy błędzie.

    Tylko istniejące zwykłe pliki w ROOT, bez dowiązań. Backupy pozostają także po
    sukcesie. Rollback obejmuje wyjątki/KeyboardInterrupt, nie SIGKILL ani zanik
    zasilania; po takim przerwaniu porównaj pliki z kopiami przed wznowieniem.
    """
    if not isinstance(outputs, dict) or not outputs:
        raise ValueError('render musi zwrócić niepustą mapę {ścieżka: bajty}, bez zapisu')
    originals, contents, modes = {}, {}, {}
    for raw, data in outputs.items():
        path = Path(os.path.abspath(ROOT / raw))
        try:
            path.relative_to(ROOT)
        except ValueError:
            raise ValueError(f'plik poza projektem: {path}') from None
        if path != path.resolve(strict=True) or not path.is_file():
            raise ValueError(f'plik musi być zwykłym plikiem bez dowiązań: {path}')
        if path in originals:
            raise ValueError(f'powtórzona ścieżka zapisu: {path}')
        if not isinstance(data, bytes):
            raise ValueError(f'render musi zwrócić bajty: {path}')
        originals[path] = path.read_bytes()
        contents[path] = data
        modes[path] = stat.S_IMODE(path.stat().st_mode)

    prepared, backups, attempted, temporary = {}, {}, [], []
    try:
        for path, data in contents.items():
            if data == originals[path]:
                continue
            backups[path] = stage_file(path, originals[path], modes[path], '.bak')
            prepared[path] = stage_file(path, data, modes[path], '.new')
            temporary.append(prepared[path])
        # Cały preflight przed pierwszą podmianą. Nie nadpisuj cudzej edycji.
        for path in contents:
            if path != path.resolve(strict=True) or path.read_bytes() != originals[path]:
                raise ValueError(f'plik zmienił się podczas przygotowania zapisu: {path}')
        for path, backup in backups.items():
            print(f'Backup: {path} -> {backup}')
        for path, staged in prepared.items():
            if path != path.resolve(strict=True) or path.read_bytes() != originals[path]:
                raise ValueError(f'plik zmienił się przed podmianą: {path}')
            attempted.append(path)
            os.replace(staged, path)
    except BaseException as error:
        failed = []
        for path in reversed(attempted):
            try:
                if path != path.resolve(strict=True):
                    raise ValueError('cel zastąpiony dowiązaniem')
                current = path.read_bytes()
                if current == originals[path]:
                    continue
                if current != contents[path]:
                    raise ValueError('cel zmieniony przez inny proces; pozostawiono jego wersję')
                if backups[path].read_bytes() != originals[path]:
                    raise ValueError('kopia uszkodzona')
                restored = stage_file(path, originals[path], modes[path], '.restore')
                temporary.append(restored)
                os.replace(restored, path)
            except BaseException as rollback_error:
                failed.append(f'{path}: {rollback_error}; backup: {backups[path]}')
        if failed:
            copies = ' | '.join(f'{path} -> {backup}' for path, backup in backups.items())
            raise RuntimeError('Niepełne cofnięcie zapisu (rollback); nie ponawiaj apply przed odzyskaniem plików. '
                               + ' | '.join(failed) + '; komplet kopii: ' + copies) from error
        raise
    finally:
        for path in temporary:
            try:
                path.unlink(missing_ok=True)
            except OSError as cleanup_error:
                print(f'Nie usunięto pliku tymczasowego {path}: {cleanup_error}', file=sys.stderr)


def cmd_apply(path):
    text = REVIEW.read_bytes().decode('utf-8')
    marker = f'<!-- tabela: {path} -->'
    if text.count(marker) != 1:
        raise ValueError(f'brak pojedynczej tabeli lub już nałożone: {path}')
    items = proposals(path)
    waiting = [i[0] for i in items if i[3] == 'do decyzji']
    if waiting:
        raise ValueError(f'nierozstrzygnięta partia (do decyzji): {waiting}; nie zapisano PL ani REVIEW')
    rows = load()
    changed = replace_all(rows, [i for i in items if i[3] in APPLIED])
    outputs = render(rows)
    if not isinstance(outputs, dict) or not outputs:
        raise ValueError('render musi zwrócić niepustą mapę {ścieżka: bajty}, bez zapisu')
    if any((ROOT / target).resolve() == REVIEW.resolve() for target in outputs):
        raise ValueError('adapter render nie może zapisywać REVIEW')
    outputs[REVIEW] = text.replace(marker, f'<!-- tabela: {path} nałożone -->').encode('utf-8')
    write_files(outputs)
    print('zmieniono wierszy:', changed)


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

    def known(name, items):
        missing = sorted({k for k, *_ in items} - cur.keys())
        if missing:
            raise ValueError(f'{name}: klucze nieobecne w danych gry: {", ".join(missing[:5])}')
        return items

    for name in reversed([n for n, done in marks if done]):
        res = []
        for k, old, new, grade, why in reversed(known(name, proposals(name))):
            after = state[k]
            if grade in APPLIED and new and after.count(new) == 1:
                before = after.replace(new, old, 1)
                state[k] = before
            elif grade in APPLIED:
                # Usunięcie lub fragment występujący kilka razy: pełnego tekstu sprzed poprawki
                # nie da się odtworzyć, więc pokaż sam zastąpiony fragment.
                before = old
            else:  # nienałożona: pokaż propozycję względem ówczesnego tekstu
                before, after = after, after.replace(old, new, 1)
            res.append((k, mark(before, old), mark(after, new), grade, why))
        out[name] = res[::-1]
    # Oczekujące pliki: propozycje względem bieżącego PL.
    for name in [n for n, done in marks if not done]:
        out[name] = [(k, mark(cur[k], old), mark(cur[k].replace(old, new, 1), new), grade, why)
                     for k, old, new, grade, why in known(name, proposals(name))]

    def table(name):
        lines = ['| Oryginał | Jest aktualnie | Propozycja | Ocena |', '|---|---|---|---|']
        lines += [f'| <sub>`{k}`</sub><br>{cell(en[k])} | {cell(b)} | {cell(a)} | {grade_cell(g, w)} |'
                  for k, b, a, g, w in out[name]]
        return '\n'.join(lines)

    text = re.sub(r'(<!-- tabela: (\S+)(?: nałożone)? -->\n).*?(<!-- /tabela -->)',
                  lambda m: m.group(1) + table(m.group(2)) + '\n' + m.group(3), text, flags=re.S)
    write_files({REVIEW: text.encode('utf-8')})
    for name, done in marks:
        counts = {g: sum(r[3] == g for r in out[name]) for g in GRADES}
        print(name, 'nałożone' if done else 'propozycje', {g: n for g, n in counts.items() if n})


def cmd_migrate(old_path):
    """Stara kopia (adapter wklejony w review_tools.py) → tools/review_adapter.py.

    Adapter dostaje prelude starego pliku (importy, ROOT, ewentualne sys.path) i sekcję ADAPTER;
    część ogólną starej kopii pomija. Nie nadpisuje istniejącego adaptera.
    """
    target = Path(__file__).resolve().parent / 'review_adapter.py'
    if target.exists():
        raise ValueError(f'{target} już istnieje; nie nadpisuję adaptera')
    text = (ROOT / old_path).read_text(encoding='utf-8')
    section = re.search(r'^# --- ADAPTER.*?^# --- /ADAPTER[^\n]*\n?', text, re.M | re.S)
    if not section:
        raise ValueError(f'{old_path}: brak sekcji # --- ADAPTER … # --- /ADAPTER; przenieś adapter ręcznie')
    prelude = text[:section.start()]
    docstring = re.match(r'\s*("{3}|\'{3}).*?\1\s*', prelude, re.S)
    if docstring:
        prelude = prelude[docstring.end():]
    header = f'"""Adapter formatu gry, wydzielony z {Path(old_path).name} przez review_tools.py migruj."""\n'
    target.write_text(header + prelude + section.group(0), encoding='utf-8')
    print('zapisano', target)
    print('Porównaj `validate` i `batches 100` ze starą kopią. Różnica = część ogólna starej kopii była zmieniana:',
          'usuń review_adapter.py i wróć do starej kopii.')


def utf8_stdio():
    """Wyjście przechwycone przez agenta na Windows ma stronę kodową (cp1250), która nie zna m.in. ≠ i →."""
    for stream in (sys.stdout, sys.stderr):
        if (stream.encoding or '').lower().replace('-', '') != 'utf8' and hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')


if __name__ == '__main__':
    utf8_stdio()
    commands = {'rozmiar': cmd_size, 'batches': cmd_batches, 'show': cmd_show, 'check': cmd_check,
                'apply': cmd_apply, 'table': cmd_table, 'completeness': cmd_completeness,
                'validate': cmd_validate, 'migruj': cmd_migrate}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    if load is None and sys.argv[1] != 'migruj' and sys.argv[1:2] + sys.argv[3:] != ['rozmiar']:
        sys.exit(f'błąd: {ADAPTER_ERROR}')
    try:
        commands[sys.argv[1]](*sys.argv[2:])
    except (ValueError, TypeError, OSError, RuntimeError) as error:
        sys.exit(f'błąd: {error}')
    except KeyboardInterrupt:
        print('przerwano; sprawdź wynik cofnięcia i zachowane backupy przed wznowieniem', file=sys.stderr)
        sys.exit(130)
