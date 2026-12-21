#!/usr/bin/env python3
"""Budowa paczki kopiującej pliki. Python jest potrzebny tylko autorowi.

python3 build.py --config config.json --payload work/integrated \
    --readme CZYTAJ_MNIE.txt --output package/dist/Gra_PL_RC1 \
    [--originals sciezka/do/czystej/gry]   # wymagane, gdy config ma version_check
"""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
MAX_VERSION_CHECK = 3


def relative(value):
    if not isinstance(value, str) or not value or '\\' in value:
        raise ValueError(f'Nieprawidłowa ścieżka względna: {value!r}')
    parts = value.split('/')
    if any(p in ('', '.', '..') or p.endswith((' ', '.')) or
           any(ord(c) < 32 or c in '<>:"|?*' for c in p) or
           re.fullmatch(r'(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?', p, re.I)
           for p in parts):
        raise ValueError(f'Niebezpieczna lub nieprzenośna ścieżka: {value!r}')
    return value


def safe_source(root, name):
    p = root
    for part in name.split('/'):
        p = p / part
        if p.is_symlink():
            raise ValueError(f'Dowiązanie w payloadzie: {p}')
    if not p.is_file():
        raise ValueError(f'Brak pliku: {p}')
    return p


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


README_FOOTER = '-----\nAutor: Brodacz. Spolszczenie powstało przy użyciu AI.'


def check_readme(text):
    """Zasady z references/czytaj-mnie.md, które da się sprawdzić automatycznie."""
    if not text.replace('\r\n', '\n').rstrip().endswith(README_FOOTER):
        raise ValueError('CZYTAJ_MNIE musi kończyć się stopką: ' + README_FOOTER.replace('\n', ' / '))
    if 'Znane ograniczenia/decyzje' not in text:
        raise ValueError('CZYTAJ_MNIE: brak sekcji „Znane ograniczenia/decyzje”')
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith('#') or '**' in line or '`' in line:
            raise ValueError(f'CZYTAJ_MNIE, wiersz {number}: Markdown w zwykłym tekście dla gracza: {line.strip()}')


def ps(value):
    return "'" + value.replace("'", "''") + "'"


RESERVED_ROOT = {'gamefiles', 'czytaj_mnie.txt', 'instaluj.sh', 'instaluj.ps1', 'instaluj.bat',
                 'odinstaluj.sh', 'odinstaluj.ps1', 'odinstaluj.bat'}


def build(config, payload, readme, output, originals=None, log=print, extra_root_files=None):
    """``extra_root_files``: {nazwa: bajty} dołożone obok instalatora (np. manifest.json)."""
    log(f'Odczyt konfiguracji: {config}')
    cfg = json.loads(config.read_text(encoding='utf-8'))
    if not isinstance(cfg, dict):
        raise ValueError('Konfiguracja musi być obiektem JSON')
    for key in ('title', 'slug', 'version', 'files', 'markers'):
        if key not in cfg:
            raise ValueError(f'Brak pola {key}')
    for key in ('title', 'slug', 'version'):
        if not isinstance(cfg[key], str) or not cfg[key] or any(ord(c) < 32 for c in cfg[key]):
            raise ValueError(f'Nieprawidłowe {key}')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', cfg['slug']):
        raise ValueError('slug: małe litery ASCII, cyfry i myślniki; nie zmieniaj go między wersjami')
    launch_options = cfg.get('launch_options', '')
    if not isinstance(launch_options, str) or (launch_options and not launch_options.isprintable()):
        raise ValueError('launch_options: wymagana jedna linia tekstu bez znaków sterujących')
    for key in ('app_id', 'process_names'):
        if key in cfg:
            log(f'Pole {key} jest ignorowane przez nowy instalator.')
    checks = cfg.get('version_check', [])
    if not isinstance(checks, list) or len(checks) > MAX_VERSION_CHECK:
        raise ValueError(f'version_check: lista maks. {MAX_VERSION_CHECK} kluczowych plików gry')
    checks = [relative(p) for p in checks]
    if len({p.casefold() for p in checks}) != len(checks):
        raise ValueError('version_check: duplikat')
    cfg.setdefault('exclude_markers', [])
    for key in ('files', 'markers', 'exclude_markers'):
        if not isinstance(cfg[key], list) or (key != 'exclude_markers' and not cfg[key]):
            raise ValueError(f'{key}: wymagana lista ścieżek (pusta tylko dla exclude_markers)')
        cfg[key] = [relative(p) for p in cfg[key]]
        folded = [p.casefold() for p in cfg[key]]
        if len(set(folded)) != len(folded):
            raise ValueError(f'{key}: duplikat lub kolizja wielkości liter')
        if any(p.startswith('.' + cfg['slug'] + '-pl/') or p == '.' + cfg['slug'] + '-pl'
               for p in folded):
            raise ValueError('Zasoby nie mogą wskazywać katalogu stanu instalatora')
    names = cfg['files']
    keep = cfg.get('keep_existing', [])
    if not isinstance(keep, list) or any(relative(p) not in names for p in keep):
        raise ValueError('keep_existing: lista ścieżek obecnych także w files')
    launchers = {f'odinstaluj-spolszczenie-{cfg["slug"]}.{ext}' for ext in ('bat', 'sh')}
    if launchers & {p.casefold() for p in names}:
        raise ValueError('files: nazwa zarezerwowana dla odinstalatora w folderze gry')
    for marker in cfg['exclude_markers']:
        excluded = marker.casefold()
        if any(path.casefold() == excluded or path.casefold().startswith(excluded + '/')
               for path in (*cfg['markers'], *names, *checks)):
            raise ValueError(f'exclude_markers: znacznik koliduje z wymaganym plikiem lub folderem: {marker}')
    if any(a.casefold().startswith(b.casefold() + '/') for a in names for b in names if a != b):
        raise ValueError('Kolizja pliku i katalogu w files')
    extra_root_files = dict(extra_root_files or {})
    for name in extra_root_files:
        if '/' in relative(name) or name.casefold() in RESERVED_ROOT:
            raise ValueError(f'Dodatkowy plik paczki koliduje z instalatorem: {name}')
    output = output.absolute()
    archive = output.with_name(output.name + '.zip')
    if output.exists() or output.is_symlink() or archive.exists() or archive.is_symlink():
        raise ValueError('Folder lub ZIP wydania już istnieje; użyj nowej wersji')
    payload = payload.resolve(strict=True)
    instructions = readme.read_text(encoding='utf-8-sig')
    if not instructions.strip() or '{{' in instructions or '@@' in instructions:
        raise ValueError('Uzupełnij CZYTAJ_MNIE przed budową')
    check_readme(instructions)
    # Wyłącznie jawne files; pozostałe wyniki integracji nie trafiają do ZIP.
    sources = [(name, safe_source(payload, name)) for name in names]
    expected = []
    if checks:
        if originals is None:
            raise ValueError('version_check wymaga --originals (folder czystej, oryginalnej gry)')
        originals = originals.resolve(strict=True)
        for name in checks:
            log(f'SHA-256 oryginału do sprawdzenia wersji: {name}')
            expected.append(sha(safe_source(originals, name)))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.copy-build-', dir=output.parent) as temp:
        root = Path(temp) / output.name
        root.mkdir()
        for index, (name, src) in enumerate(sources, 1):
            log(f'[{index}/{len(sources)}] Pakuję: {name}...')
            dest = root / 'GameFiles' / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dest)  # z prawami (np. wykonywalny run_bepinex.sh)
            log(f'[{index}/{len(sources)}] Spakowano: {name}')
        log('Przygotowuję instalatory Windows i Linux (bez Pythona u gracza).')
        lists = {'files': names, 'markers': cfg['markers'], 'exclude_markers': cfg['exclude_markers'],
                 'keep_existing': keep,
                 'check_files': checks, 'check_hashes': expected}
        shell_cfg = '\n'.join(f'{k.upper()}={shlex.quote(cfg[k])}' for k in ('title', 'slug', 'version'))
        shell_cfg += '\nLAUNCH_OPTIONS=' + shlex.quote(launch_options)
        ps_cfg = '\n'.join(f'${k} = {ps(cfg[k])}' for k in ('title', 'slug', 'version'))
        for k, values in lists.items():
            shell_cfg += '\n' + k.upper() + '=(' + ' '.join(map(shlex.quote, values)) + ')'
            ps_cfg += '\n$' + k + ' = @(' + ', '.join(map(ps, values)) + ')'
        for name, encoding, data in [('instaluj.sh', 'utf-8', shell_cfg), ('instaluj.ps1', 'utf-8-sig', ps_cfg)]:
            text = (HERE / (name + '.in')).read_text(encoding='utf-8').replace('@@CONFIG@@', data)
            (root / name).write_text(text, encoding=encoding, newline='\n')
        (root / 'odinstaluj.sh').write_text('#!/usr/bin/env bash\nexec bash "$(dirname -- "$0")/instaluj.sh" --uninstall "$@"\n', encoding='utf-8')
        (root / 'odinstaluj.ps1').write_text('& "$PSScriptRoot/instaluj.ps1" -Uninstall @args\nexit $LASTEXITCODE\n', encoding='utf-8-sig')
        for uninstall in (False, True):
            name = 'odinstaluj' if uninstall else 'instaluj'
            bat = ['@echo off', 'setlocal DisableDelayedExpansion', 'set "TOOLBOX_PAUSE_IN_BAT=1"',
                   'if not exist "%~dp0instaluj.ps1" goto incomplete']
            if not uninstall:
                bat.append('if not exist "%~dp0GameFiles\\" goto incomplete')
            bat.extend([
                'powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0instaluj.ps1" '
                + ('-Uninstall ' if uninstall else '') + '%*',
                'set "result=%errorlevel%"',
                'if not "%result%"=="0" if not "%result%"=="2" set "result=1"',
                'goto finish', ':incomplete',
                'echo Najpierw rozpakuj CALE archiwum ZIP do osobnego folderu,',
                f'echo a potem uruchom {name}.bat z rozpakowanego folderu.',
                'set "result=1"', ':finish',
                'if not defined TOOLBOX_NO_PAUSE set /p "close=Nacisnij Enter, aby zamknac... "',
                'exit /b %result%',
            ])
            (root / (name + '.bat')).write_bytes(('\r\n'.join(bat) + '\r\n').encode('ascii'))
        (root / 'CZYTAJ_MNIE.txt').write_text(instructions, encoding='utf-8')
        for name, data in extra_root_files.items():
            (root / name).write_bytes(data)
        for name in ('instaluj.sh', 'odinstaluj.sh'):
            (root / name).chmod(0o755)
        zip_path = Path(temp) / archive.name
        log(f'Tworzę ZIP: {archive.name}...')
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
            for p in sorted(root.rglob('*')):
                if p.is_file():
                    z.write(p, p.relative_to(root.parent).as_posix())
        log('Sprawdzam ZIP i zgodność z folderem wydania...')
        with zipfile.ZipFile(zip_path) as z:
            if z.testzip():
                raise ValueError('Błędny ZIP')
            for p in root.rglob('*'):
                if p.is_file() and z.read(p.relative_to(root.parent).as_posix()) != p.read_bytes():
                    raise ValueError('ZIP różni się od folderu wydania')
        root.rename(output)
        try:
            zip_path.rename(archive)
        except OSError:
            if output.exists() and not root.exists():
                output.rename(root)
            raise
    log(f'Folder wydania: {output}')
    log(f'ZIP: {archive}')


def run_build(config, payload, readme, output, originals=None):
    """Osobny log każdej próby, poza ZIP; również dla błędów wejścia."""
    output = output.absolute()
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(prefix=output.name + '-build-', suffix='.log', dir=output.parent)
    except OSError:
        fd, name = tempfile.mkstemp(prefix='copy-build-', suffix='.log')
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        def log(message):
            line = f'[{datetime.now():%Y-%m-%d %H:%M:%S}] {message}'
            stream.write(line + '\n')
            stream.flush()
            print(line, flush=True)

        log(f'Log budowy: {name}')
        try:
            build(config, payload, readme, output, originals, log=log)
        except (ValueError, OSError, zipfile.BadZipFile) as error:
            log(f'BŁĄD budowy: {error}')
            log(f'Log budowy: {name}')
            return 1
        except KeyboardInterrupt:
            log('PRZERWANO budowę; nie uznawaj częściowych wyników za gotowe wydanie.')
            log(f'Log budowy: {name}')
            return 130
        log('Budowa zakończona sukcesem.')
        log(f'Log budowy: {name}')
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('config', 'payload', 'readme', 'output'):
        parser.add_argument('--' + flag, required=True, type=Path)
    parser.add_argument('--originals', type=Path, help='Czyste oryginały gry do policzenia version_check')
    try:
        parser.exit(run_build(**vars(parser.parse_args())))
    except (ValueError, OSError) as error:
        parser.exit(1, f'Błąd: {error}\n')
