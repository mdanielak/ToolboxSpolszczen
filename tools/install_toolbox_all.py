#!/usr/bin/env python3
"""Instaluj lub aktualizuj toolbox dla wybranych lub wszystkich providerów.

  install_toolbox_all.py --agy --projekt <gra> [--aktualizuj] [--zmien-zrodlo]
  install_toolbox_all.py --codex --projekt <gra> [--aktualizuj] [--zmien-zrodlo]
  install_toolbox_all.py --claude --projekt <gra> [--aktualizuj] [--zmien-zrodlo]
  install_toolbox_all.py --all --projekt <gra> [--aktualizuj] [--zmien-zrodlo]
      Można też łączyć flagi providerów (np. --agy --claude).

  install_toolbox_all.py --wszystkie-gry [--katalog DIR ...] [--podglad] [--zmien-zrodlo]
      Znajdź gry z zainstalowanym toolboxem (biblioteki Steam + podane katalogi)
      i zaktualizuj w każdej tylko providery, które już tam są (--aktualizuj).
"""

import argparse
import contextlib
import importlib.util
import io
import os
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

# (nazwa, moduł instalatora, manifest świadczący o instalacji)
PROVIDERS = (
    ('Antigravity', 'install_toolbox_agy.py', Path('.agents/toolbox-manifest.json')),
    ('Codex', 'install_toolbox.py', Path('.codex/toolbox-manifest.json')),
    ('Claude Code', 'install_toolbox_claude.py', Path('.claude/toolbox-manifest.json')),
)


def load(module_file):
    spec = importlib.util.spec_from_file_location(module_file[:-3], TOOLS / module_file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def installed(project):
    return [provider for provider in PROVIDERS if (project / provider[2]).is_file()]


def run(project, providers, *, update, change_source, quiet=False):
    """Uruchom instalatory po kolei; zwróć listę (nazwa, błąd lub None, liczba zmian)."""
    results = []
    for name, module_file, _ in providers:
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output) if quiet else contextlib.nullcontext():
                result = load(module_file).install(project, update=update, change_source=change_source)
            results.append((name, None, result.get('changed', 0)))
        except (OSError, ValueError) as error:
            results.append((name, str(error), 0))
            break
    return results


def steam_libraries():
    """Katalogi steamapps/common ze standardowych miejsc i z libraryfolders.vdf."""
    home = Path.home()
    steam_roots = [home / '.steam/steam', home / '.steam/debian-installation', home / '.local/share/Steam',
                   home / '.var/app/com.valvesoftware.Steam/.local/share/Steam']
    for variable in ('ProgramFiles(x86)', 'ProgramFiles'):
        if os.environ.get(variable):
            steam_roots.append(Path(os.environ[variable]) / 'Steam')
    libraries = []
    for root in steam_roots:
        libraries.append(root)
        vdf = root / 'steamapps/libraryfolders.vdf'
        if vdf.is_file():
            text = vdf.read_text(encoding='utf-8', errors='replace')
            libraries += [Path(p.replace('\\\\', '\\')) for p in re.findall(r'"path"\s+"([^"]+)"', text)]
    return [library / 'steamapps/common' for library in libraries]


def find_projects(directories):
    """Projekty z manifestem toolboxa: sam katalog lub jego bezpośrednie podkatalogi."""
    found, seen = [], set()
    for directory in directories:
        if not directory.is_dir():
            continue
        candidates = [directory] + sorted(p for p in directory.iterdir() if p.is_dir())
        for candidate in candidates:
            # Rzeczywista ścieżka: instalator odmawia pracy przez dowiązania (np. ~/.steam/steam).
            real = candidate.resolve()
            if real not in seen and installed(real):
                seen.add(real)
                found.append(real)
    return found


def update_all(args):
    directories = steam_libraries() + [Path(d).expanduser() for d in args.katalog]
    projects = find_projects(directories)
    if not projects:
        print('Nie znaleziono gier z toolboxem. Podaj katalog: --katalog <dir>')
        return 1
    failures = 0
    for project in projects:
        providers = installed(project)
        names = ', '.join(name for name, _, _ in providers)
        if args.podglad:
            print(f'{project}  [{names}]')
            continue
        results = run(project, providers, update=True, change_source=args.zmien_zrodlo, quiet=True)
        errors = [(name, error) for name, error, _ in results if error]
        changed = sum(count for _, _, count in results)
        print(f'{"BŁĄD" if errors else "OK  "} {project.name}  [{names}]  zmienionych plików: {changed}')
        for name, error in errors:
            print(f'     {name}: {error}', file=sys.stderr)
        failures += bool(errors)
    print(f'Gier: {len(projects)}, z błędem: {failures}' + (' (podgląd — nic nie zmieniono)' if args.podglad else ''))
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument('--projekt', type=Path, help='katalog gry do instalacji lub aktualizacji')
    target.add_argument('--wszystkie-gry', action='store_true', help='zaktualizuj toolbox we wszystkich grach')
    parser.add_argument('--agy', action='store_true', help='Gemini Antigravity')
    parser.add_argument('--codex', action='store_true', help='Codex CLI')
    parser.add_argument('--claude', action='store_true', help='Claude Code')
    parser.add_argument('--all', action='store_true', help='wszystkie trzy providery naraz')
    parser.add_argument('--aktualizuj', action='store_true')
    parser.add_argument('--zmien-zrodlo', action='store_true', help='Jawnie zaakceptuj nowa sciezke toolboxa')
    parser.add_argument('--katalog', action='append', default=[],
                        help='dodatkowy katalog z grami (z --wszystkie-gry; można powtórzyć)')
    parser.add_argument('--podglad', action='store_true', help='z --wszystkie-gry: tylko wypisz gry')
    args = parser.parse_args()
    if args.wszystkie_gry:
        if args.agy or args.codex or args.claude or args.all:
            parser.error('Nie łącz --wszystkie-gry z flagami providerów (aktualizuje tylko zainstalowane providery).')
        return update_all(args)
    selected = [
        PROVIDERS[i]
        for i, enabled in enumerate((args.all or args.agy, args.all or args.codex, args.all or args.claude))
        if enabled
    ]
    if not selected:
        parser.error('Wybierz providera: --agy, --codex, --claude lub --all')
    results = run(args.projekt, selected, update=args.aktualizuj, change_source=args.zmien_zrodlo)
    for name, error, _ in results:
        if error:
            print(f'Blad ({name}): {error}', file=sys.stderr)
            return 1
    print('Zainstalowano: ' + ', '.join(name for name, _, _ in results))
    return 0


if __name__ == '__main__':
    sys.exit(main())
