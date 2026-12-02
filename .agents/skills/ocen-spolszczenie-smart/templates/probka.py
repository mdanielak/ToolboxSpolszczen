#!/usr/bin/env python3
"""Przekrojowa, powtarzalna próbka EN/PL do oceny spolszczenia (ocen-spolszczenie-smart).

    python probka.py --adapter tools/review_tools.py --glosariusz translation/glossary.md \\
        --postac "Ava" --postac "Kapitan|CAPTAIN" [--sceny "Dialog"] -o work/ocena/probka.tsv \\
        [--n 200] [--ziarno 2026-11-22]

Czyta wiersze [klucz, EN, PL] z adaptera projektu (``load()``) - w kolejności plików, czyli
z grubsza w kolejności gry - i wybiera po równo z początku, środka i końca gry:

* interfejs: krótkie napisy (menu, przyciski, opcje),
* fragmenty scen dialogowych (kolejne wiersze w kolejności pliku, głównie zdania),
* wypowiedzi wskazanych postaci (``--postac`` = wyrażenie regularne dopasowane do klucza
  albo tekstu EN/PL); ta sama postać z pierwszej i drugiej połowy gry - spójność głosu,
* wiersze z nazwami własnymi z glosariusza,
* najdłuższe teksty (opisy, samouczki), reszta losowo.

Pomija wpisy puste i PL == EN. Wynik TSV: grupa, część gry, klucz, EN, PL, plus podsumowanie
na stdout. Ta sama data (ziarno) = ta sama próbka. Python 3.11+, tylko biblioteka standardowa.
Niczego w projekcie nie zmienia.
"""
import argparse
import csv
import datetime as dt
import importlib.util
import random
import re
import sys
from pathlib import Path

QUOTA = {"interfejs": 0.20, "sceny": 0.35, "postacie": 0.20, "nazwy": 0.10, "dlugie": 0.07}
SENTENCE_END = re.compile(r"[.!?…:;]\s*$")
PARTS = ("początek", "środek", "koniec")


def load_rows(adapter: Path):
    spec = importlib.util.spec_from_file_location("review_tools_projektu", adapter)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(adapter.parent))
    spec.loader.exec_module(module)
    if not callable(getattr(module, "load", None)):
        # review_tools.py bez działającego adaptera: jego własny opis błędu zamiast „NoneType”.
        raise SystemExit(f"błąd: {getattr(module, 'ADAPTER_ERROR', f'{adapter} nie ma funkcji load()')}")
    return [(str(k), str(en), str(pl)) for k, en, pl in module.load()]


_TABLE_SEP = re.compile(r"^\|\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)*\|?\s*$")


def glossary_names(path: Path | None) -> list[str]:
    """Nazwy własne z glosariusza: 1. kolumna tabel (bez nagłówków) i hasła list."""
    if path is None or not path.is_file():
        return []
    names = set()
    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        cell = None
        if line.startswith("|"):
            if _TABLE_SEP.match(line.strip()) or (i + 1 < len(lines) and _TABLE_SEP.match(lines[i + 1].strip())):
                continue
            cell = line.strip("|").split("|")[0]
        elif re.match(r"\s*[-*]\s", line):
            cell = re.split(r"\s[—–-]\s|:|→|=", line.split(maxsplit=1)[-1])[0]
        if cell:
            cell = cell.strip(" *`\"'")
            if 2 < len(cell) < 40 and cell[:1].isupper() and not set(cell) <= set("-:| "):
                names.add(cell)
    return sorted(names, key=len, reverse=True)


def _common_prefix(keys: list[str]) -> str:
    first, last = min(keys), max(keys)
    n = 0
    while n < min(len(first), len(last)) and first[n] == last[n]:
        n += 1
    return first[:n]


def part_of(index: int, total: int) -> int:
    return min(2, index * 3 // max(total, 1))


def build(rows, names, characters, n, seed, scene_pattern=None):
    rng = random.Random(seed)
    total = len(rows)
    usable = [(i, k, en, pl) for i, (k, en, pl) in enumerate(rows) if pl.strip() and pl != en]
    used: set[int] = set()
    out = []

    def take(group, candidates, limit):
        added = 0
        for i, k, en, pl in candidates:
            if added >= limit:
                break
            if i not in used:
                used.add(i)
                out.append((group, PARTS[part_of(i, total)], k, en, pl))
                added += 1

    def spread(candidates, count):
        """Po równo z początku, środka i końca gry (losowo w każdej części)."""
        result = []
        for part in range(3):
            pool = [c for c in candidates if part_of(c[0], total) == part]
            rng.shuffle(pool)
            result += pool[:-(-count // 3)]
        return result

    quota = {g: round(n * f) for g, f in QUOTA.items()}
    ui = [r for r in usable if len(r[2].split()) <= 4 and len(r[2]) <= 40 and not SENTENCE_END.search(r[2])]
    take("interfejs", spread(ui, quota["interfejs"]), quota["interfejs"])

    # sceny: okna kolejnych wierszy (kolejność pliku = kolejność rozmowy), w których większość
    # to zdania; pierwszeństwo dla okien, w których klucze mają wspólny początek (ta sama scena)
    window = 12
    per_scene = max(6, min(window, quota["sceny"] // 6))
    windows = []
    dialog = [r for r in usable if scene_pattern is None or scene_pattern.search(r[1])]
    starts = list(range(0, len(dialog) - per_scene + 1, max(1, per_scene // 2)))
    if starts and starts[-1] != len(dialog) - per_scene:
        starts.append(len(dialog) - per_scene)  # ostatnie okno, żeby koniec dialogów też był w puli
    for start in starts:
        chunk = dialog[start:start + per_scene]
        if sum(len(r[2].split()) >= 3 for r in chunk) < per_scene * 0.75:
            continue
        keys = [r[1] for r in chunk]
        common = len(_common_prefix(keys))
        windows.append((common, start, chunk))
    for part in range(3):
        pool = [w for w in windows if part_of(w[2][0][0], total) == part]
        rng.shuffle(pool)
        pool.sort(key=lambda w: -min(w[0], 12))      # wspólny początek klucza ≥ 12 znaków = pewna scena
        for _common, _start, chunk in pool[:2]:
            take("sceny", chunk, per_scene)

    share = max(4, quota["postacie"] // max(len(characters), 1))
    for pattern in characters:
        rx = re.compile(pattern, re.IGNORECASE)
        lines = [r for r in usable if rx.search(r[1]) or rx.search(r[2]) or rx.search(r[3])]
        half = len(lines) // 2
        early, late = lines[:half], lines[half:]
        rng.shuffle(early)
        rng.shuffle(late)
        take("postacie", early[:share // 2] + late[:share - share // 2], share)

    with_names = [r for r in usable if any(name in r[3] or name in r[2] for name in names[:300])]
    take("nazwy", spread(with_names, quota["nazwy"]), quota["nazwy"])
    longest = sorted(usable, key=lambda r: -len(r[2]))[:quota["dlugie"] * 3]
    take("dlugie", longest[::3], quota["dlugie"])
    rest = list(usable)
    rng.shuffle(rest)
    take("inne", rest, max(0, n - len(out)))
    return out, len(usable), total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--adapter", type=Path, default=Path("tools/review_tools.py"))
    ap.add_argument("--glosariusz", type=Path, default=Path("translation/glossary.md"))
    ap.add_argument("--postac", action="append", default=[],
                    help="wyrażenie regularne postaci (klucz, EN lub PL); 3-5 postaci: główna i poboczne")
    ap.add_argument("--sceny", metavar="WZORZEC",
                    help="wyrażenie regularne kluczy plików dialogowych, np. 'Dialog|^ink:' "
                         "(gdy sceny trafiają na opisy przedmiotów)")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--ziarno", default=dt.date.today().isoformat())
    ap.add_argument("-o", type=Path, required=True)
    args = ap.parse_args()
    rows = load_rows(args.adapter)
    names = glossary_names(args.glosariusz)
    scene_rx = re.compile(args.sceny) if args.sceny else None
    sample, usable, total = build(rows, names, args.postac, args.n, args.ziarno, scene_rx)
    args.o.parent.mkdir(parents=True, exist_ok=True)
    with args.o.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["grupa", "część gry", "klucz", "EN", "PL"])
        writer.writerows(sample)
    counts: dict[str, dict[str, int]] = {}
    for group, part, *_ in sample:
        counts.setdefault(group, {}).setdefault(part, 0)
        counts[group][part] += 1
    print(f"wpisów: {total}; przetłumaczonych (PL ≠ EN, niepuste): {usable} ({usable / max(total, 1):.0%})")
    print(f"próbka: {len(sample)} wierszy -> {args.o} (ziarno {args.ziarno})")
    for group, parts in counts.items():
        print(f"  {group:10} " + ", ".join(f"{p}: {c}" for p, c in parts.items()))
    print(f"nazw własnych z glosariusza: {len(names)}")
    if not args.postac:
        print("UWAGA: bez --postac próbka nie obejmuje głosów konkretnych postaci")


def utf8_stdio():
    """Wyjście przechwycone przez agenta na Windows ma stronę kodową (cp1250), która nie zna m.in. ≠ i →."""
    for stream in (sys.stdout, sys.stderr):
        if (stream.encoding or '').lower().replace('-', '') != 'utf8' and hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')


if __name__ == "__main__":
    utf8_stdio()
    main()
