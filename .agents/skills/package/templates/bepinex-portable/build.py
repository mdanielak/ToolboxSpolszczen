#!/usr/bin/env python3
"""Build a portable BepInEx overlay ZIP from a prepared runtime and plugin.

No network, dependency downloads, game binaries, or executable patching.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath

PLATFORMS = ('win-x86-mono', 'win-x64-mono', 'win-x64-il2cpp',
             'linux-x64-mono', 'linux-x64-il2cpp')
SKIP_FILES = {'.DS_Store', 'Thumbs.db'}
DENY_GAME_SUFFIXES = {'.exe', '.pak', '.assets', '.ress'}
GENERATED_FILES = ('CZYTAJ_MNIE.txt', 'manifest.json')


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def validate_paths(files, label):
    """Reject ZIP member names colliding on case-insensitive Windows filesystems.

    Also reject file/directory conflicts (e.g. README and readme/child.txt).
    Directory spelling may differ if it represents the same directory.
    """
    paths = {}
    for name in files:
        canonical = name.casefold()
        previous = paths.get(canonical)
        if previous is not None:
            raise ValueError(f'{label}: kolizja nazw (Windows): {previous} <> {name}')
        paths[canonical] = name
    for name in files:
        segments = name.split('/')
        for i in range(1, len(segments)):
            parent = '/'.join(segments[:i]).casefold()
            if parent in paths:
                raise ValueError(f'{label}: konflikt plik/katalog: {paths[parent]} <> {name}')


def validate_generated_names(overlay):
    """Never overwrite user-supplied runtime/plugin files with generated files."""
    for generated in GENERATED_FILES:
        key = generated.casefold()
        for path in overlay:
            if path.casefold() == key or path.casefold().startswith(key + '/'):
                raise ValueError(f'Kolizja z plikiem generatora {generated}: {path}')


def inspect_tree(root, label):
    if not root.is_dir() or root.is_symlink():
        raise ValueError(f'{label}: katalog nie istnieje lub jest dowiązaniem: {root}')
    content = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        base = Path(base)
        for dir_name in dirs:
            d = base / dir_name
            if d.is_symlink():
                raise ValueError(f'{label}: symlink w katalogu: {d}')
        for name in files:
            f = base / name
            if f.is_symlink() or not f.is_file():
                raise ValueError(f'{label}: nieprawidłowy typ pliku: {f}')
            if name in SKIP_FILES:
                continue
            relative = f.relative_to(root).as_posix()
            if not PurePosixPath(relative).parts or '..' in PurePosixPath(relative).parts:
                raise ValueError(f'{label}: niebezpieczna ścieżka: {relative}')
            content[relative] = (f.read_bytes(), bool(f.stat().st_mode & stat.S_IXUSR))
    if not content:
        raise ValueError(f'{label}: pusty katalog: {root}')
    validate_paths(content, label)
    return content


def validate_runtime(runtime, platform):
    # No inference from game version. Explicitly require the selected bootstrap.
    keys = {x.casefold() for x in runtime}
    if not any(x.startswith('bepinex/core/') and x.endswith('.dll') for x in keys):
        raise ValueError('Runtime nie zawiera BepInEx/core/*.dll')
    if platform.startswith('win-'):
        if 'winhttp.dll' not in keys or 'doorstop_config.ini' not in keys:
            raise ValueError('Windows BepInEx wymaga winhttp.dll i doorstop_config.ini')
    else:
        # Linux distributions have different layouts. Require a launcher explicitly.
        if 'run_bepinex.sh' not in keys:
            raise ValueError('Linux BepInEx wymaga run_bepinex.sh')
    if 'il2cpp' in platform and not any('il2cpp' in key for key in keys):
        raise ValueError('Wybrano IL2CPP, ale runtime nie zawiera komponentów IL2CPP')


def make_overlay(runtime, plugin, allow_pl_bundles=False):
    out = dict(runtime)
    validate_paths(runtime, 'runtime BepInEx')
    validate_paths(plugin, 'plugin spolszczenia')
    plugin_roots_with_dll = {
        parts[0].casefold()
        for path in plugin
        if (parts := PurePosixPath(path).parts)
        and len(parts) == 2 and parts[1].lower().endswith('.dll')
    }
    pl_bundles = []
    for path, content in plugin.items():
        # Plugin paths are relative to BepInEx/plugins, never arbitrary bootstraps.
        suffix = Path(path).suffix.casefold()
        if suffix in {'.exe', '.bat', '.ps1', '.sh', *DENY_GAME_SUFFIXES}:
            raise ValueError(f'Plugin zawiera nieoczekiwany skrypt/plik gry: {path}')
        if suffix == '.bundle':
            parts = PurePosixPath(path).parts
            valid_location = (len(parts) >= 3 and parts[1].casefold() == 'assets'
                              and parts[0].casefold() in plugin_roots_with_dll)
            if not allow_pl_bundles:
                raise ValueError(f'AssetBundle PL wymaga jawnej opcji --allow-pl-bundles: {path}')
            if not valid_location:
                raise ValueError(f'AssetBundle PL musi być w <mod>/assets/ i mieć <mod>/*.dll: {path}')
            pl_bundles.append('BepInEx/plugins/' + path)
        target = 'BepInEx/plugins/' + path
        if target.casefold() in (existing.casefold() for existing in out):
            raise ValueError(f'Kolizja pluginu z runtime: {target}')
        out[target] = content
    if not any(p.casefold().endswith('.dll') for p in plugin):
        raise ValueError('Brak DLL pluginu (nakładka BepInEx nie działa bez kodu hooków)')
    validate_paths(out, 'nakładka BepInEx')
    validate_generated_names(out)
    # Refuse shipping game files even when placed inside runtime; permit only explicitly
    # opted-in PL bundles under a mod-owned plugin assets subtree.
    allowed_bundles = {path.casefold() for path in pl_bundles}
    for path in out:
        top = path.split('/')[0]
        suffix = Path(path).suffix.casefold()
        if (top.casefold().endswith('_data') or suffix in DENY_GAME_SUFFIXES
                or (suffix == '.bundle' and path.casefold() not in allowed_bundles)):
            raise ValueError(f'Podejrzenie oryginalnego pliku gry w nakładce: {path}')
    return out


def create(runtime_dir, plugin_dir, title, platform, output, allow_pl_bundles=False):
    runtime = inspect_tree(Path(runtime_dir), 'runtime BepInEx')
    plugin = inspect_tree(Path(plugin_dir), 'plugin spolszczenia')
    validate_runtime(runtime, platform)
    overlay = make_overlay(runtime, plugin, allow_pl_bundles=allow_pl_bundles)
    output = Path(output)
    if output.suffix.lower() != '.zip':
        raise ValueError('Output powinien kończyć się na .zip')
    if output.exists():
        raise ValueError('Wydanie już istnieje: ' + str(output))
    if not title.strip():
        raise ValueError('Tytuł jest pusty')
    instructions = f'''{title} — spolszczenie (portable BepInEx)

Platforma/loader: {platform}
Wymagane: właściwa wersja gry oraz zgodny runtime BepInEx.

INSTALACJA:
1. Wyłącz grę.
2. Wykonaj kopię zapasową folderu gry lub przynajmniej plików o takich
   samych nazwach jak w tym ZIP (gdy były już zainstalowane).
3. Rozpakuj ZAWARTOŚĆ archiwum do głównego folderu gry,
   obok pliku wykonywalnego gry. Nie dodawaj pośredniego podfolderu.
4. Jeśli system/Proton wymaga launch options dla BepInEx, zastosuj je
   zgodnie z dokumentacją użytej wersji loadera.
5. Uruchom grę i sprawdź log BepInEx oraz działanie polskich tekstów.

USUWANIE:
Przywróć wcześniej zachowane pliki i usuń wyłącznie pliki należące
jednoznacznie do tego wydania. NIE kasuj całego katalogu BepInEx, jeśli
zawiera inne mody lub pliki użytkownika. ZIP nie zawiera auto-uninstallera.

UWAGA: ZIP jest nakładką, nie instaluje Pythona ani pakietów systemowych.
Samo utworzenie ZIP nie potwierdza kompatybilności z grą ani Protonem.
'''
    # make_overlay preflight checked both names before either file was added.
    overlay['CZYTAJ_MNIE.txt'] = (instructions.encode('utf-8-sig'), False)
    manifest = {'format': 'BepInEx-portable-overlay-v1', 'title': title,
                'platform': platform,
                'pl_asset_bundles': sorted(p for p in overlay if p.casefold().endswith('.bundle')),
                'files': {key: {'sha256': sha256(raw), 'size': len(raw)}
                          for key, (raw, executable) in sorted(overlay.items())}}
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    overlay['manifest.json'] = (manifest_bytes, False)
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix('.zip.part')
    # Exclusive creation: never clobber another build's .part or follow an
    # existing symlink. Keep the handle for writing and verification.
    if tmp.exists() or tmp.is_symlink():
        raise ValueError('Plik roboczy już istnieje: ' + str(tmp))
    try:
        temp_file = tmp.open('x+b')
    except FileExistsError as exc:
        raise ValueError('Plik roboczy już istnieje: ' + str(tmp)) from exc
    try:
        with temp_file:
            with zipfile.ZipFile(temp_file, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name, (content, executable) in sorted(overlay.items()):
                    info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                    info.compress_type = zipfile.ZIP_DEFLATED
                    info.create_system = 3
                    info.external_attr = ((0o755 if executable else 0o644) & 0xffff) << 16
                    z.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            temp_file.flush()
            temp_file.seek(0)
            with zipfile.ZipFile(temp_file, 'r') as z:
                if z.testzip() is not None:
                    raise ValueError('Niepoprawny wynik ZIP')
                for name, (content, _executable) in overlay.items():
                    if z.read(name) != content:
                        raise ValueError('Różne bajty w ZIP: ' + name)
        # Same directory/filesystem: hard-link creates output atomically,
        # failing if another process created the final ZIP meanwhile.
        # replace() would silently overwrite that unrelated ZIP.
        os.link(tmp, output)
    finally:
        tmp.unlink(missing_ok=True)
    # Log separate from player ZIP, adjacent and structured.
    log = output.with_suffix('.build.log')
    log.write_text(f'OK {dt.datetime.now(dt.timezone.utc).isoformat()}\n'
                   f'Tytuł: {title}\nPlatforma: {platform}\n'
                   f'Liczba plików: {len(overlay)}\nZIP: {output} ({output.stat().st_size} bajtów)\n')
    return output, log, len(overlay)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--bepinex', required=True, help='Rozpakowana dystrybucja runtime BepInEx')
    ap.add_argument('--plugin', required=True, help='Pliki pluginu PL, względnie do BepInEx/plugins/')
    ap.add_argument('--title', required=True)
    ap.add_argument('--platform', choices=PLATFORMS, required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--allow-pl-bundles', action='store_true',
                    help='Jawnie dołącz własne AssetBundle PL z <mod>/assets/ i pluginem <mod>/*.dll')
    args = ap.parse_args()
    try:
        out, log, n = create(args.bepinex, args.plugin, args.title, args.platform, args.output, allow_pl_bundles=args.allow_pl_bundles)
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        ap.exit(2, f'BŁĄD: {e}\n')
    print(f'OK: {out} ({n} plików)\nLog: {log}')


if __name__ == '__main__':
    main()
