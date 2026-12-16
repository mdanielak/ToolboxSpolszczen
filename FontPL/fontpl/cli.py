"""Wiersz poleceń FontPL.

    python -m fontpl sprawdz FONT...
    python -m fontpl napraw FONT... [-o KATALOG] [--znaki ąę] [--przebuduj]
    python -m fontpl podglad FONT [--przed ORYGINAŁ] -o podglad.png
    python -m fontpl glify FONT --rozmiar 64 [--sdf 8] -o KATALOG
    python -m fontpl tmp-lista BUNDLE_LUB_ASSETS...
    python -m fontpl tmp-wstaw BUNDLE --ttf Font_PL.ttf -o WYJŚCIE [--asset "Nazwa SDF"]
    python -m fontpl tmp-podglad BUNDLE -o podglad.png
    python -m fontpl unity-fonty KATALOG_GRY
    python -m fontpl unity-napraw KATALOG_GRY -o work/fonts/unity
    python -m fontpl katalog-aa catalog.bin --bundle STARY=NOWY -o WYJŚCIE
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import render
from .corpus import FONT_SUFFIXES, family_style
from .fix import Options, fix_file, load, parse_instance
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
        fonts = load(path)
        try:
            for i, font in enumerate(fonts):
                statuses = report(font, chars)
                rows.append({"plik": str(path), "krój": i, "nazwa": " ".join(family_style(font)),
                             "brakuje": "".join(s.char for s in statuses if not s.ok),
                             "szczegóły": {s.char: s.state.value + (f" ({s.detail})" if s.detail else "")
                                           for s in statuses if not s.ok}})
        finally:
            for font in fonts:
                font.close()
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


def _pixel_options(args):
    from .pixel_art import profiles
    return dict(adaptive_marks=getattr(args, "adaptacyjne_znaki", False),
                pixel_art=getattr(args, "pixel_art", "auto"),
                pixel_profiles=profiles(getattr(args, "profile_bitmap", None)))


def _pixel_args(parser):
    parser.add_argument("--pixel-art", choices=["auto", "A", "B", "C", "off"], default="auto",
                        help="małe bitmapy TMP: A dawca, B kompaktowy, C cieniowany")
    parser.add_argument("--profile-bitmap", metavar="JSON", help="warianty wg nazw assetów TMP")


def _font_options(args, **extra) -> Options:
    """Wspólne flagi naprawy fontu (``napraw`` i ``unity-napraw``) -> Options; ValueError przy złej instancji."""
    return Options(**_pixel_options(args), rebuild_ogoneks=args.przebuduj_ogonki,
                   drawn_accents=args.rysowane_akcenty,
                   mirror_grave=not args.bez_lustra_grawisu,
                   widen_l=args.poszerz_l,
                   instance=parse_instance(args.instancja),
                   drop_bitmaps=args.usun_bitmapy,
                   overwrite_unused=args.nadpisz_nieuzywane,
                   lower_from_upper=args.male_z_wielkich,
                   **extra)


def cmd_fix(args) -> int:
    try:
        options = _font_options(args, chars=args.znaki, replace=args.przebuduj,
                                twin_dirs=None if args.bez_blizniaka else tuple(args.blizniaki or ()))
    except ValueError as exc:
        print(f"BŁĄD     {exc}")
        return 1
    pairs = [(src, _target(src, args)) for src in _expand(args.fonty)]
    # Przed jakimkolwiek zapisem: oryginał nadpisuje tylko --w-miejscu (z kopią .orig),
    # a dwa fonty o tej samej nazwie nie mogą trafić do jednego pliku wyniku.
    inputs = {src.resolve() for src, _ in pairs}
    if not args.w_miejscu:
        seen: dict[str, Path] = {}
        for src, dst in pairs:
            if dst.resolve() in inputs:
                print(f"BŁĄD     {src}: wynik nadpisałby oryginał; wskaż inny -o albo użyj --w-miejscu")
                return 1
            key = str(dst.resolve()).casefold()
            if key in seen:
                print(f"BŁĄD     {src} i {seen[key]} dałyby ten sam plik {dst}; naprawiaj je osobno")
                return 1
            seen[key] = src
    if args.podglad:
        previews = [dst.with_suffix(".png").resolve() for _, dst in pairs]
        if set(previews) & inputs or len(set(previews)) != len(previews):
            print("BŁĄD     kolizja ścieżek podglądów")
            return 1
    failed = False
    incomplete = False
    for src, dst in pairs:
        if args.w_miejscu:
            backup = src.with_name(src.name + ".orig")
            if not backup.exists():
                shutil.copy2(src, backup)
        try:
            results = fix_file(src, dst, options)
        except (FontWriteError, RuntimeError, ValueError, OSError) as exc:
            print(f"BŁĄD     {src}: {exc}")
            failed = True
            continue
        partial = args.w_miejscu and any(r.skipped for r in results)
        changed = not partial and any(r.changed for r in results)
        if partial:
            print(f"POMINIĘTO {src}: niepełny wynik, przerwano zapis")
        print(f"{'NAPRAWA' if changed else 'BEZ ZMIAN':9} {src}" + (f"  ->  {dst}" if changed else ""))
        for r in results:
            for b in r.built:
                print(f"            {b.letter.char}  {b.method:9} {b.source}")
            incomplete |= bool(r.skipped)
            for char, why in r.skipped:
                print(f"            {char}  POMINIĘTO {why}")
            for warning in r.warnings:
                print(f"            ! {warning}")
        if changed and args.podglad:
            png = dst.with_suffix(".png")
            render.preview(dst, png, before=src if not args.w_miejscu else src.with_name(src.name + ".orig"))
            print(f"            podgląd: {png}")
    return 1 if failed else (3 if incomplete else 0)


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
        return 3
    return 0


# --- TextMeshPro (UnityPy) ---------------------------------------------------------

def cmd_tmp_list(args) -> int:
    from . import tmp_format, unity_tmp
    chars = "".join(letter.char for letter in parse_chars(args.znaki))
    incomplete = False
    for path in args.pliki:
        env = unity_tmp.load_env(path)
        found = unity_tmp.font_assets(env, Path(args.typetree_z) if args.typetree_z else None)
        if not found:
            print(f"BRAK TMP  {path}")
            continue
        for a in found:
            t = a.tree
            missing = a.missing(chars)
            incomplete |= bool(missing)
            w, h, pad, pt, _, _ = tmp_format.atlas_info(t)
            mode = tmp_format.atlas_render_mode(t)
            kind = "stary format" if a.old_format else a.mode
            print(f"{'OK' if not missing else 'BRAKUJE':9} {path} [{a.name}] {kind}, "
                  f"atlas {w}x{h}, pt {pt}, padding {pad}, tryb {mode}, "
                  f"źródłowy font: {'tak' if (t.get('m_SourceFontFile') or {}).get('m_PathID') else 'nie'}"
                  + (f"\n            brakuje: {missing}" if missing else ""))
    return 3 if incomplete else 0


def cmd_tmp_patch(args) -> int:
    from . import unity_tmp
    chars = "".join(letter.char for letter in parse_chars(args.znaki)) if args.znaki else ALL
    typetree = Path(args.typetree_z) if args.typetree_z else None
    src, dst = Path(args.plik), Path(args.o)
    try:
        results = unity_tmp.patch_file(src, dst, Path(args.ttf) if args.ttf else None, args.asset or None, chars,
                                       spread=args.spread, typetree_from=typetree, replace=args.przebuduj,
                                       options=Options(**_pixel_options(args), drawn_accents=args.rysowane_akcenty,
                                                       mirror_grave=not args.bez_lustra_grawisu))
    except (ValueError, OSError) as exc:
        print(f"BŁĄD     {src}: {exc}")
        return 1
    for r in results:
        rep = r.report
        print(f"{'WSTAWIONO' if rep.added else 'BEZ ZMIAN':9} [{r.asset}] {''.join(rep.added)}"
              + (f", kerning +{rep.kerning_pairs}" if rep.kerning_pairs else "")
              + (f", atlas powiększony do {rep.grown_to[0]}x{rep.grown_to[1]} (materiałów: {r.materials})"
                 if rep.grown_to else ""))
        for char, source in rep.sources.items():
            print(f"            {char}  {source}")
        for char, why in rep.skipped:
            print(f"            {char}  POMINIĘTO {why}")
    warnings = []
    verified = unity_tmp.verify(dst, chars, typetree, results, warnings)
    for warning in warnings:
        print(f"UWAGA     {warning}")
    missing = {name: m for name, m in verified.items()
               if not args.asset or name in args.asset}
    bad = {name: m for name, m in missing.items() if m}
    print(f"ZAPIS     {dst} (ponowny odczyt: " + ("OK" if not bad else f"brak {bad}") + ")")
    print("            Addressables: zaktualizuj CRC/rozmiar bundla w katalogu (catalog.json/.bin) - "
          "patrz lekcje silnika Unity.")
    return 1 if bad else (3 if any(r.report.skipped for r in results) else 0)


def cmd_tmp_preview(args) -> int:
    from . import unity_tmp
    env = unity_tmp.load_env(args.plik)
    assets = [a for a in unity_tmp.font_assets(env, Path(args.typetree_z) if args.typetree_z else None)
              if not args.asset or a.name in args.asset]
    if not assets:
        print("nie znaleziono pasujących font assetów TMP")
        return 1
    if args.warianty:
        from .pixel_art import compare
        try:
            sheet = compare(assets, adaptive_marks=args.adaptacyjne_znaki)
        except ValueError as exc:
            print(f"BŁĄD     {exc}")
            return 1
    else:
        sheet = unity_tmp.preview_sheet(assets, args.tekst, scale=args.skala)
    Path(args.o).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.o)
    print(args.o)
    return 0


# --- cała gra Unity ------------------------------------------------------------------------

def cmd_unity_scan(args) -> int:
    from . import unity_game
    chars = "".join(letter.char for letter in parse_chars(args.znaki))
    try:
        result = unity_game.scan(Path(args.gra), chars, bundles=not args.bez_bundli)
    except ValueError as exc:
        print(f"BŁĄD     {exc}")
        return 1
    if args.json:
        from dataclasses import asdict
        print(json.dumps(asdict(result), ensure_ascii=False, indent=1))
    else:
        print(unity_game.render_scan(result))
    incomplete = any(f.missing and not f.note for f in result.fonts) or any(
        t.missing or not t.readable for t in result.tmp)
    return 3 if incomplete else 0


def cmd_unity_fix(args) -> int:
    from . import unity_game
    chars = "".join(letter.char for letter in parse_chars(args.znaki))
    out = Path(args.o)
    twins = None if args.bez_blizniaka else tuple(args.blizniaki or ())
    try:
        font_options = _font_options(args)
        before, report = unity_game.fix_game(Path(args.gra), out, chars, bundles=not args.bez_bundli,
                                             twin_dirs=twins, previews=not args.bez_podgladu,
                                             only=tuple(args.tylko or ()), skip=tuple(args.pomin or ()),
                                             fix_dynamic=args.napraw_dynamiczne, font_options=font_options)
    except ValueError as exc:
        print(f"BŁĄD     {exc}")
        return 1
    after = (unity_game.verify_output(out, report, chars, tuple(args.tylko or ()), tuple(args.pomin or ()),
                                       fix_dynamic=args.napraw_dynamiczne)
             if report.files else [])
    (out / "FONT-raport.md").parent.mkdir(parents=True, exist_ok=True)
    (out / "FONT-raport.md").write_text(unity_game.render_report(before, report, after), "utf-8")
    for title, items in (("FONT", report.fonts), ("ATLAS", report.atlases), ("KATALOG", report.catalog),
                         ("PLIK", report.files), ("PODGLĄD", report.previews), ("PROBLEM", report.problems),
                         ("BŁĄD", report.errors)):
        for item in items:
            print(f"{title:9} {item}")
    print(f"RAPORT    {out / 'FONT-raport.md'}")
    if not report.files:
        print("BEZ ZMIAN nic do naprawienia albo nic nie dało się naprawić (zob. PROBLEM)")
    for problem in after:
        print(f"ODCZYT    {problem}")
    return 1 if after or report.errors else 0


def cmd_catalog(args) -> int:
    from . import addressables
    catalog = Path(args.katalog)
    data = catalog.read_bytes()
    for pair in args.bundle:
        old, _, new = pair.partition("=")
        if not new:
            print(f"BŁĄD     --bundle wymaga postaci ORYGINAŁ=ZMIENIONY: {pair}")
            return 1
        old_p, new_p = Path(old), Path(new)
        try:
            data, change = addressables.update_catalog(catalog.name, data, old_p.name,
                                                       old_p.read_bytes(), new_p.read_bytes())
        except (ValueError, OSError) as exc:
            print(f"BŁĄD     {exc}")
            return 1
        print(f"KATALOG   {change.bundle}: rozmiar {change.old_size} -> {change.new_size}, "
              f"CRC {change.old_crc:08x} -> {change.new_crc:08x} ({change.note})")
    out = Path(args.o)
    inputs = {Path(p).resolve() for pair in args.bundle for p in pair.split("=", 1)}
    if out.resolve() == catalog.resolve() or out.resolve() in inputs:
        print("BŁĄD     ścieżka wyniku pokrywa się z plikiem wejściowym")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"ZAPIS     {out}")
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
    p.add_argument("--przebuduj-ogonki", action="store_true",
                   help="złóż od nowa wszystkie glify z ogonkiem (ąęĄĘ)")
    p.add_argument("--blizniaki", action="append", metavar="KATALOG",
                   help="gdzie szukać pełnej wersji tego kroju (domyślnie fonty systemowe)")
    p.add_argument("--bez-blizniaka", action="store_true", help="nie szukaj pełnej wersji kroju")
    p.add_argument("--rysowane-akcenty", action="store_true",
                   help="rysuj kreski od zera zamiast brać dawców z fontu")
    p.add_argument("--bez-lustra-grawisu", action="store_true",
                   help="nie używaj lustra grawisu (`) jako kreski")
    p.add_argument("--poszerz-l", action="store_true",
                   help="poszerz ł/Ł gdy ukośna kreska wystaje poza obrys litery bazowej")
    p.add_argument("--instancja", metavar="OSIE",
                   help="zrób instancję statyczną fontu zmiennego, np. wght=700 lub default")
    p.add_argument("--usun-bitmapy", action="store_true",
                   help="usuń osadzone bitmapy (EBDT/EBLC/CBDT/CBLC/sbix)")
    p.add_argument("--nadpisz-nieuzywane", action="store_true",
                   help="przy limicie 65535 glifów nadpisz nieużywane/PUA/CJK sloty")
    p.add_argument("--male-z-wielkich", action="store_true",
                   help="w fontach wyłącznie wersalikowych zmapuj brakujące małe litery na wielkie")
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

    p = sub.add_parser("tmp-lista", help="font assety TextMeshPro w pliku Unity i brakujące litery")
    p.add_argument("pliki", nargs="+", help="bundle / .assets")
    p.add_argument("--znaki", help="domyślnie 18 polskich liter")
    p.add_argument("--typetree-z", metavar="PLIK", help="plik z typetree TMP (gdy .assets go nie ma)")
    p.set_defaults(func=cmd_tmp_list)

    p = sub.add_parser("tmp-wstaw", help="wstaw brakujące litery do statycznego atlasu TMP")
    p.add_argument("plik", help="bundle / .assets z font assetem (czytany z miejsca, nienadpisywany)")
    p.add_argument("--ttf", help="font z kompletem liter (np. po fontpl napraw); bez niego litery "
                                 "są składane w atlasie: baza z atlasu + znak z FontPL")
    p.add_argument("-o", required=True, metavar="WYJŚCIE", help="ścieżka zapisu zmienionego pliku")
    p.add_argument("--asset", action="append", help="nazwa font assetu (domyślnie wszystkie)")
    p.add_argument("--znaki", help="domyślnie 18 polskich liter")
    p.add_argument("--spread", type=float, help="rozpiętość SDF w px (domyślnie padding + 1, jak TMP)")
    p.add_argument("--przebuduj", action="store_true", help="zastąp także litery, które asset ma")
    p.add_argument("--rysowane-akcenty", action="store_true",
                   help="w składaniu w atlasie rysuj kreski od zera zamiast brać dawców")
    p.add_argument("--bez-lustra-grawisu", action="store_true",
                   help="w składaniu w atlasie nie używaj lustra grawisu (`)")
    p.add_argument("--typetree-z", metavar="PLIK", help="plik z typetree TMP (gdy .assets go nie ma)")
    _pixel_args(p)
    p.set_defaults(func=cmd_tmp_patch)

    p = sub.add_parser("tmp-podglad", help="napis złożony z atlasu TMP (to, co pokaże gra) do PNG")
    p.add_argument("plik")
    p.add_argument("-o", required=True, metavar="PLIK.png")
    p.add_argument("--asset", action="append")
    p.add_argument("--tekst", default=render.SAMPLE)
    p.add_argument("--skala", type=float, default=1.0)
    p.add_argument("--typetree-z", metavar="PLIK")
    p.add_argument("--warianty", action="store_true", help="porównaj bitmapy A/B/C w skali 1× i 5×")
    p.set_defaults(func=cmd_tmp_preview)

    p = sub.add_parser("unity-fonty", help="rekonesans fontów całej gry Unity (fonty, atlasy TMP, użycia)")
    p.add_argument("gra", help="katalog gry albo jej katalog *_Data")
    p.add_argument("--znaki", help="domyślnie 18 polskich liter")
    p.add_argument("--bez-bundli", action="store_true", help="pomiń bundle z StreamingAssets")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_unity_scan)

    p = sub.add_parser("unity-napraw", help="napraw fonty gry Unity: TTF w zasobach Font, atlasy TMP, katalog")
    p.add_argument("gra", help="katalog gry albo jej katalog *_Data (tylko czytany)")
    p.add_argument("-o", required=True, metavar="KATALOG",
                   help="wyjście: zmienione pliki w ścieżkach względem gry + FONT-raport.md + podglądy")
    p.add_argument("--znaki", help="domyślnie 18 polskich liter")
    p.add_argument("--bez-bundli", action="store_true")
    p.add_argument("--blizniaki", action="append", metavar="KATALOG",
                   help="gdzie szukać pełnej wersji kroju (domyślnie fonty systemowe)")
    p.add_argument("--bez-blizniaka", action="store_true")
    p.add_argument("--bez-podgladu", action="store_true")
    p.add_argument("--tylko", action="append", metavar="NAZWA",
                   help="napraw tylko fonty/atlasy o nazwie zawierającej NAZWA (wymusza też inne alfabety)")
    p.add_argument("--pomin", action="append", metavar="NAZWA", help="pomiń fonty/atlasy o tej nazwie")
    p.add_argument("--napraw-dynamiczne", action="store_true",
                   help="napraw dynamiczne atlasy TMP (m_IsReadable, .resS inline, MultiAtlas=1)")
    p.add_argument("--rysowane-akcenty", action="store_true",
                   help="rysuj kreski od zera zamiast brać dawców (TTF i atlasy TMP)")
    p.add_argument("--przebuduj-ogonki", action="store_true",
                   help="złóż od nowa wszystkie glify z ogonkiem (ąęĄĘ)")
    p.add_argument("--bez-lustra-grawisu", action="store_true",
                   help="nie używaj lustra grawisu (`) jako kreski (TTF i atlasy TMP)")
    p.add_argument("--poszerz-l", action="store_true",
                   help="poszerz ł/Ł gdy ukośna kreska wystaje poza obrys litery bazowej")
    p.add_argument("--instancja", metavar="OSIE",
                   help="zrób instancję statyczną fontów zmiennych fvar (np. default lub wght=700)")
    p.add_argument("--usun-bitmapy", action="store_true",
                   help="usuń osadzone bitmapy w naprawianych TTF (EBDT/EBLC/CBDT/CBLC/sbix)")
    p.add_argument("--nadpisz-nieuzywane", action="store_true",
                   help="przy 65535 glifach w TTF nadpisz nieużywane/PUA/CJK sloty")
    p.add_argument("--male-z-wielkich", action="store_true",
                   help="w fontach bez a..z zmapuj małe polskie litery na wielkie")
    _pixel_args(p)
    p.set_defaults(func=cmd_unity_fix)

    p = sub.add_parser("katalog-aa", help="popraw CRC i rozmiar zmienionych bundli w katalogu Addressables")
    p.add_argument("katalog", help="oryginalny catalog.bin / catalog.json gry (tylko czytany)")
    p.add_argument("--bundle", action="append", required=True, metavar="ORYGINAŁ=ZMIENIONY")
    p.add_argument("-o", required=True, metavar="WYJŚCIE")
    p.set_defaults(func=cmd_catalog)

    for command in ("napraw", "unity-napraw", "tmp-wstaw", "tmp-podglad"):
        sub.choices[command].add_argument("--adaptacyjne-znaki", action="store_true",
                                          help="inne proporcje ł/Ł i ogonków oraz skalowanie znaków bitmapowych")
    args = ap.parse_args(argv)
    return args.func(args)
