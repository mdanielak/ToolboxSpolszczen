#!/usr/bin/env python3
"""Przenieś zamknięte rundy review z docs/REVIEW.md do docs/archiwum/.

Użycie (z katalogu głównego repo spolszczenia):
  python3 tools/archiwizuj_review.py            pokaż, co zostanie przeniesione (nic nie zapisuje)
  python3 tools/archiwizuj_review.py --wykonaj  przenieś

Sekcja (nagłówek ## lub ###) trafia do archiwum, gdy wszystkie jej tabele
(<!-- tabela: … -->) mają znacznik „nałożone” i nagłówek nie jest chroniony
(zakres, metoda, stan, podsumowanie, wnioski, decyzje, otwarte, ograniczenia,
archiwum). Sekcje z otwartą tabelą zostają; nałożone tabele z zostających sekcji
też idą do archiwum (w ich miejscu zostaje odnośnik), więc w REVIEW.md zostają
tylko otwarte tabele. Pod chronionym nagłówkiem ##
(np. „Podsumowanie”) każdy podrozdział ### oceniany jest osobno.

Wynik: docs/archiwum/REVIEW-<data>.md (dopisywane przy kilku uruchomieniach
tego samego dnia), pliki review-fixNN.json przeniesione do docs/archiwum/review/
oraz sekcja „## Archiwum review” w REVIEW.md z odnośnikami i następnym numerem
pliku propozycji. Narzędzie review_tools.py (table/apply) działa dalej, bo
przetwarza tylko tabele, które zostały w REVIEW.md.
"""

import argparse
import datetime
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
DOCS = ROOT / 'docs'
REVIEW = DOCS / 'REVIEW.md'
ARCHIVE = DOCS / 'archiwum'
FIX_ARCHIVE = ARCHIVE / 'review'

MARK = re.compile(r'<!-- tabela: (\S+)( nałożone)? -->')
HEADING = re.compile(r'^(#{2,3}) (.*)$')
FIX_NUMBER = re.compile(r'review-fix(\d+)\.json$')
# Chronione są nagłówki, które ZACZYNAJĄ się od tych słów („Stan”, „Do decyzji”, „Wnioski z review”);
# „Partia 458 — decyzja o zasadzce” to zwykła partia.
PROTECTED = re.compile(r'^(zakres|metod|stan\b|podsumow|wnios|decyzj|do decyzji|otwart|znane ograniczen|'
                       r'ograniczen|archiwum)', re.IGNORECASE)
INDEX_HEADING = '## Archiwum review'


def split_units(text):
    """Podziel tekst na (nagłówek, poziom, treść); pierwsza jednostka to wstęp bez nagłówka."""
    lines = text.splitlines(keepends=True)
    starts, fence = [], False
    for number, line in enumerate(lines):
        if line.lstrip().startswith('```'):
            fence = not fence
        elif not fence and (match := HEADING.match(line.rstrip('\n'))):
            starts.append((number, len(match.group(1)), match.group(2).strip()))
    units = [('', 0, ''.join(lines[:starts[0][0]] if starts else lines))]
    parent_protected = True  # ### przed pierwszym ## to samodzielne jednostki
    for index, (start, level, title) in enumerate(starts):
        if level == 2:
            parent_protected = bool(PROTECTED.search(title))
        # Pod niechronionym ## podrozdziały należą do rodzica (jedna jednostka).
        if level == 3 and not parent_protected:
            continue
        end = len(lines)
        for next_start, next_level, _ in starts[index + 1:]:
            if next_level == 2 or (level == 3 or parent_protected):
                end = next_start
                break
        units.append((title, level, ''.join(lines[start:end])))
    return units


def archivable(title, level, body):
    if not title or title == INDEX_HEADING[3:] or PROTECTED.search(title):
        return False
    marks = MARK.findall(body)
    return all(done for _, done in marks)


def fix_number(name):
    match = FIX_NUMBER.search(name)
    return int(match.group(1)) if match else 0


APPLIED_TABLE = re.compile(r'<!-- tabela: (\S+) nałożone -->\n.*?<!-- /tabela -->\n?', re.S)


def plan(text, archive_name):
    """Zwróć (zostające jednostki, przenoszone jednostki).

    Nałożona tabela w zostającej sekcji (np. pod „Podsumowaniem”) też trafia do archiwum, a w jej
    miejscu zostaje odnośnik. review_tools.py table odtwarza nałożone tabele kolejno wstecz
    od bieżącego PL, więc po wyjęciu części z nich pozostałe nałożone tabele zmieniłyby treść.
    W REVIEW.md zostają tylko otwarte tabele, liczone wyłącznie z bieżącego PL.
    """
    keep, move = [], []
    for title, level, body in split_units(text):
        if archivable(title, level, body):
            move.append((title, level, body))
            continue
        tables = [m.group(0) for m in APPLIED_TABLE.finditer(body)]
        if tables:
            body = APPLIED_TABLE.sub(lambda m: f'Tabela `{m.group(1)}` (nałożona) — w '
                                     f'`docs/archiwum/{archive_name}`.\n', body)
            heading = f'### Tabele z sekcji „{title or "wstęp"}”\n\n'
            move.append((f'Tabele z sekcji „{title}”', 3, heading + '\n'.join(tables) + '\n'))
        keep.append((title, level, body))
    return keep, move


def index_section(old_text, entry, next_number):
    """Zbuduj sekcję „Archiwum review”, zachowując wcześniejsze wpisy."""
    rows = []
    match = re.search(r'^## Archiwum review\n(.*?)(?=^## |\Z)', old_text, re.M | re.S)
    if match:
        rows = [line for line in match.group(1).splitlines() if line.startswith('| ') and '---' not in line
                and not line.startswith('| Data')]
    rows.append(entry)
    return (f'{INDEX_HEADING}\n\n'
            'Zamknięte rundy (wszystkie tabele nałożone) przeniesiono do archiwum. Nie czytaj ich przy\n'
            'wznowieniu ani ocenie; sięgaj tylko po konkretne ID. Numeracja propozycji jest wspólna z archiwum.\n\n'
            f'**Następny plik propozycji:** `docs/review-fix{next_number:02d}.json`\n\n'
            '| Data | Sekcji | Tabel | Pliki propozycji | Archiwum |\n|---|---:|---:|---|---|\n'
            + '\n'.join(rows) + '\n')


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f'.{path.name}.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--wykonaj', action='store_true', help='zapisz zmiany (domyślnie tylko plan)')
    parser.add_argument('--data', default=datetime.date.today().isoformat(), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not REVIEW.is_file():
        sys.exit(f'błąd: brak {REVIEW.relative_to(ROOT)} (uruchom z katalogu głównego repo spolszczenia)')

    raw = REVIEW.read_bytes()
    text = raw.decode('utf-8').replace('\r\n', '\n')  # REVIEW.md zapisany na Windows może mieć CRLF
    archive_file = ARCHIVE / f'REVIEW-{args.data}.md'
    keep, move = plan(text, archive_file.name)
    moved_marks = [name for _, _, body in move for name, _ in MARK.findall(body)]
    all_numbers = [fix_number(name) for name, _ in MARK.findall(text)]
    all_numbers += [fix_number(p.name) for p in FIX_ARCHIVE.glob('review-fix*.json')]
    all_numbers += [fix_number(p.name) for p in DOCS.glob('review-fix*.json')]
    next_number = max(all_numbers, default=0) + 1
    open_tables = sum(1 for _, done in MARK.findall(text) if not done)

    moved_size = sum(len(body.encode('utf-8')) for _, _, body in move)
    print(f'REVIEW.md: {len(raw) // 1024} KB, sekcji do archiwum: {len(move)}, tabel: {len(moved_marks)}, '
          f'zostaje otwartych tabel: {open_tables}, zysk ok. {moved_size // 1024} KB')
    for title, level, _ in move[:8]:
        print(f'  → {"#" * level} {title[:90]}')
    if len(move) > 8:
        print(f'  … i {len(move) - 8} kolejnych')
    if not move:
        print('nic do archiwizacji')
        return
    if not args.wykonaj:
        print('tryb podglądu; dodaj --wykonaj, aby przenieść')
        return

    ARCHIVE.mkdir(exist_ok=True)
    FIX_ARCHIVE.mkdir(exist_ok=True)
    header = '' if archive_file.exists() else (
        f'# Archiwum review — {args.data}\n\nPrzeniesione z `docs/REVIEW.md` przez `archiwizuj_review.py`. '
        'Pliki propozycji: `docs/archiwum/review/`.\n\n')
    body = ''.join(unit for _, _, unit in move)
    # Ścieżki tabel w archiwum wskazują przeniesione pliki.
    body = MARK.sub(lambda m: m.group(0).replace(m.group(1), m.group(1).replace(
        'docs/', 'docs/archiwum/review/', 1) if m.group(1).startswith('docs/review-fix') else m.group(1)), body)

    numbers = sorted(fix_number(name) for name in moved_marks if fix_number(name))
    files = f'review-fix{numbers[0]:02d}…{numbers[-1]:02d}' if numbers else '—'
    entry = (f'| {args.data} | {len(move)} | {len(moved_marks)} | {files} | '
             f'[{archive_file.name}](archiwum/{archive_file.name}) |')
    kept_units = [unit for unit in keep if unit[0] != INDEX_HEADING[3:]]
    kept = ''.join(unit for _, _, unit in kept_units).rstrip('\n') + '\n\n'
    new_review = kept + index_section(text, entry, next_number)

    existing_archive = archive_file.read_text(encoding='utf-8') if archive_file.exists() else ''
    write_atomic(archive_file, (existing_archive + header + body).encode('utf-8'))
    write_atomic(REVIEW, new_review.encode('utf-8'))
    moved_files = 0
    for name in moved_marks:
        source = ROOT / name
        if name.startswith('docs/review-fix') and source.is_file():
            shutil.move(str(source), FIX_ARCHIVE / source.name)
            moved_files += 1
    print(f'zapisano: {archive_file.relative_to(ROOT)}, przeniesiono plików propozycji: {moved_files}, '
          f'REVIEW.md: {len(new_review.encode("utf-8")) // 1024} KB; następny: review-fix{next_number:02d}.json')


def utf8_stdio():
    """Wyjście przechwycone przez agenta na Windows ma stronę kodową (cp1250), która nie zna m.in. ≠ i →."""
    for stream in (sys.stdout, sys.stderr):
        if (stream.encoding or '').lower().replace('-', '') != 'utf8' and hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')


if __name__ == '__main__':
    utf8_stdio()
    main()
