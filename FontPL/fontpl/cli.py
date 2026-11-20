"""Wiersz poleceń FontPL.

    python -m fontpl sprawdz FONT...
    python -m fontpl napraw FONT... [-o KATALOG] [--znaki ąę] [--przebuduj]
    python -m fontpl podglad FONT [--przed ORYGINAŁ] -o podglad.png
    python -m fontpl glify FONT --rozmiar 64 [--sdf 8] -o KATALOG
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import render
from .corpus import FONT_SUFFIXES, family_style
from .fix import Options, fix_file, load
from .inspect import report
from .polish import ALL, parse_chars
from .writer import FontWriteError


def _expand(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            out.extend(p for p in sorted(path.rglob("*")) if p.suffix.lower() in FONT_SUFFIXES)
        elif path.is_file():
            out.append(path)
        else:
            raise SystemExit(f"nie ma takiego pliku: {path}")
    if not out:
        raise SystemExit("nie znaleziono żadnego fontu")
    return out


# --- sprawdz ---------------------------------------------------------------------

def cmd_check(args) -> int:
    chars = "".join(letter.char for letter in parse_chars(args.znaki))
    rows = []
    for path in _expand(args.fonty):
        for i, font in enumerate(load(path)):
            statuses = report(font, chars)
            rows.append({"plik": str(path), "krój": i, "nazwa": " ".join(family_style(font)),
                         "brakuje": "".join(s.char for s in statuses if not s.ok),
                         "szczegóły": {s.char: s.state.value + (f" ({s.detail})" if s.detail else "")
                                       for s in statuses if not s.ok}})
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        for row in rows:
            verdict = "OK" if not row["brakuje"] else ("NIE" if len(row["brakuje"]) == len(chars)
                                                        else "CZĘŚCIOWO")
            print(f"{verdict:9} {row['plik']} [{row['nazwa']}]")
            for char, detail in row["szczegóły"].items():
                print(f"            {char}: {detail}")
    return 0 if all(not r["brakuje"] for r in rows) else 3


# --- napraw ----------------------------------------------------------------------

def _target(src: Path, args) -> Path:
    if args.w_miejscu:
        return src
    return Path(args.o) / f"{src.stem}{src.suffix}" if args.o else src.with_name(f"{src.stem}_PL{src.suffix}")


def cmd_fix(args) -> int:
    options = Options(chars=args.znaki, replace=args.przebuduj,
                      twin_dirs=None if args.bez_blizniaka else tuple(args.blizniaki or ()))
    failed = False
    for src in _expand(args.fonty):
        dst = _target(src, args)
        if args.w_miejscu:
            backup = src.with_name(src.name + ".orig")
            if not backup.exists():
                shutil.copy2(src, backup)
        try:
            results = fix_file(src, dst, options)
        except (FontWriteError, RuntimeError, ValueError) as exc:
            print(f"BŁĄD     {src}: {exc}")
            failed = True
            continue
        changed = any(r.changed for r in results)
        print(f"{'NAPRAWA' if changed else 'BEZ ZMIAN':9} {src}" + (f"  ->  {dst}" if changed else ""))
        for r in results:
            for b in r.built:
                print(f"            {b.letter.char}  {b.method:9} {b.source}")
            for char, why in r.skipped:
                print(f"            {char}  POMINIĘTO {why}")
            for warning in r.warnings:
                print(f"            ! {warning}")
        if changed and args.podglad:
            png = dst.with_suffix(".png")
            render.preview(dst, png, before=src if not args.w_miejscu else src.with_name(src.name + ".orig"))
            print(f"            podgląd: {png}")
    return 1 if failed else 0


# --- podglad / glify -------------------------------------------------------------------

def cmd_preview(args) -> int:
    out = render.preview(Path(args.font), Path(args.o), before=Path(args.przed) if args.przed else None,
                         index=args.indeks, text=args.tekst)
    print(out)
    return 0


def cmd_glyphs(args) -> int:
    chars = args.znaki or ALL
    glyphs = render.export_glyphs(Path(args.font), Path(args.o), args.rozmiar, chars,
                                  sdf_spread=args.sdf, index=args.indeks)
    print(f"{len(glyphs)} glifów -> {args.o} (metryki: glyphs.json)")
    missing = "".join(c for c in dict.fromkeys(chars) if c not in {g.char for g in glyphs})
    if missing:
        print(f"POMINIĘTO (font ich nie ma): {missing}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):  # konsola Windows (cp1250) i polskie znaki
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="fontpl", description="Polskie znaki w fontach gier.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("sprawdz", help="które polskie litery font naprawdę ma")
    p.add_argument("fonty", nargs="+", help="pliki albo katalogi")
    p.add_argument("--znaki", help="tylko te litery (domyślnie wszystkie 18)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("napraw", help="dorób brakujące polskie litery")
    p.add_argument("fonty", nargs="+", help="pliki albo katalogi")
    where = p.add_mutually_exclusive_group()
    where.add_argument("-o", metavar="KATALOG", help="zapisz do katalogu (domyślnie obok: *_PL.ttf)")
    where.add_argument("--w-miejscu", action="store_true", help="nadpisz plik (kopia: *.orig)")
    p.add_argument("--znaki", help="tylko te litery, np. ąę")
    p.add_argument("--przebuduj", action="store_true",
                   help="złóż od nowa także litery, które font ma (np. brzydkie)")
    p.add_argument("--blizniaki", action="append", metavar="KATALOG",
                   help="gdzie szukać pełnej wersji tego kroju (domyślnie fonty systemowe)")
    p.add_argument("--bez-blizniaka", action="store_true", help="nie szukaj pełnej wersji kroju")
    p.add_argument("--podglad", action="store_true", help="zapisz też PNG przed/po")
    p.set_defaults(func=cmd_fix)

    p = sub.add_parser("podglad", help="arkusz PNG do akceptacji wyglądu")
    p.add_argument("font")
    p.add_argument("-o", required=True, metavar="PLIK.png")
    p.add_argument("--przed", metavar="ORYGINAŁ", help="pokaż też font przed naprawą")
    p.add_argument("--indeks", type=int, default=0, help="krój w pliku .ttc")
    p.add_argument("--tekst", default=render.SAMPLE)
    p.set_defaults(func=cmd_preview)

    p = sub.add_parser("glify", help="glify do atlasu: PNG (maska albo SDF) + metryki JSON")
    p.add_argument("font")
    p.add_argument("-o", required=True, metavar="KATALOG")
    p.add_argument("--rozmiar", type=int, required=True, help="px na em (Sampling Point Size w TMP)")
    p.add_argument("--sdf", type=int, metavar="PX", help="pole odległości z tym marginesem (Padding w TMP)")
    p.add_argument("--znaki", help="domyślnie 18 polskich liter")
    p.add_argument("--indeks", type=int, default=0)
    p.set_defaults(func=cmd_glyphs)

    args = ap.parse_args(argv)
    return args.func(args)
