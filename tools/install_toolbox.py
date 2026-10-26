#!/usr/bin/env python3
"""Local Codex installer. Python 3.11+, stdlib only; no network/model calls."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import tomllib
import uuid

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path('.codex/toolbox-manifest.json')
POINTER = Path('.codex/TOOLBOXSPOLSZCZEN.txt')
START = '<!-- ToolboxSpolszczen: begin -->'
END = '<!-- ToolboxSpolszczen: end -->'
ENGINE = '.agents/skills/game-recon/references/engines/'


def check_path(path):
    """Reject links/junctions anywhere in an existing path, including ancestors."""
    for entry in (*reversed(path.parents), path):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
            raise ValueError(f'Dowiazanie/junction: {entry}')
        if entry != path and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f'Rodzic nie jest katalogiem: {entry}')
        if entry == path and not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
            raise ValueError(f'Nieobslugiwany plik: {entry}')


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    check_path(path)
    handle, temporary = tempfile.mkstemp(prefix=path.name + '.toolbox-', dir=path.parent)
    try:
        with os.fdopen(handle, 'wb') as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def source_files(source):
    files = {}
    skills_base = source / '.agents/skills'
    check_path(skills_base)
    if not skills_base.is_dir():
        raise ValueError(f'Brak sekcji: {skills_base}')
    for path in sorted(skills_base.rglob('*')):
        check_path(path)
        if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
            files[path.relative_to(source)] = path.read_bytes()
    provider_codex = source / 'providers/codex'
    use_provider = (provider_codex / 'agents').is_dir() and not (source / '.codex/agents').is_dir()
    agents_base = provider_codex / 'agents' if use_provider else source / '.codex/agents'
    check_path(agents_base)
    if not agents_base.is_dir():
        raise ValueError(f'Brak sekcji: {agents_base}')
    for path in sorted(agents_base.rglob('*')):
        check_path(path)
        if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
            rel = Path('.codex/agents') / path.relative_to(agents_base)
            files[rel] = path.read_bytes()
    for short in ('config.toml', 'workflow.md'):
        candidate = (source / '.codex' / short) if (source / '.codex' / short).is_file() else (provider_codex / short)
        check_path(candidate)
        files[Path('.codex') / short] = candidate.read_bytes()
    tomllib.loads(files[Path('.codex/config.toml')].decode('utf-8'))
    for relative, data in files.items():
        if relative.parent == Path('.codex/agents') and relative.suffix == '.toml':
            tomllib.loads(data.decode('utf-8'))
    return files


def agent_document(existing, instruction):
    block = f'{START}\n{instruction.strip()}\n{END}\n'
    if START not in existing and END not in existing:
        return existing.rstrip() + ('\n\n' if existing.strip() else '') + block
    if existing.count(START) != 1 or existing.count(END) != 1:
        raise ValueError('Niejednoznaczne znaczniki toolboxa w AGENTS.md')
    first, last = existing.index(START), existing.index(END)
    if first > last:
        raise ValueError('Odwrocone znaczniki toolboxa w AGENTS.md')
    return existing[:first] + block.rstrip('\n') + existing[last + len(END):]


def install(project, *, source=ROOT, update=False, change_source=False):
    project = Path(os.path.abspath(project))
    source = Path(os.path.abspath(source))
    check_path(project)
    check_path(source)
    if not project.is_dir():
        raise ValueError(f'Projekt musi istniec: {project}')
    if project == source or source.is_relative_to(project) or project.is_relative_to(source):
        raise ValueError('Projekt i toolbox musza byc oddzielnymi drzewami')
    for name in ('.codex', '.agents', '.agents/skills', '.codex/agents'):
        check_path(project / name)
    for special in (MANIFEST, POINTER, Path('AGENTS.md')):
        check_path(project / special)
    old_manifest = None
    if (project / MANIFEST).exists():
        old_manifest = json.loads((project / MANIFEST).read_text(encoding='utf-8'))
        if not isinstance(old_manifest, dict) or old_manifest.get('format') != 1:
            raise ValueError('Nieznany format manifestu toolboxa')
    if (project / POINTER).exists():
        previous = (project / POINTER).read_text(encoding='utf-8').strip()
        if previous != str(source) and not (update and change_source):
            raise ValueError(f'Inne zrodlo: {previous}; nowe: {source}. '
                             'Uzyj --aktualizuj --zmien-zrodlo po sprawdzeniu sciezek.')
    payload = source_files(source)
    agents = project / 'AGENTS.md'
    if agents.exists() and not agents.is_file():
        raise ValueError(f'Konflikt plik/katalog: {agents}')
    agents_src = source / 'providers/codex/AGENTS.md'
    if not agents_src.is_file():
        agents_src = source / 'AGENTS.md'
    check_path(agents_src)
    instruction = agents_src.read_text(encoding='utf-8')
    existing_agents = agents.read_text(encoding='utf-8') if agents.exists() else ''
    payload[Path('AGENTS.md')] = agent_document(existing_agents, instruction).encode('utf-8')
    payload[POINTER] = (str(source) + '\n').encode('utf-8')
    changes, skipped, preserved = {}, [], []
    for relative, data in payload.items():
        destination = project / relative
        check_path(destination)
        if destination.exists():
            if not destination.is_file():
                raise ValueError(f'Konflikt plik/katalog: {destination}')
            current = destination.read_bytes()
            if current == data:
                skipped.append(str(relative))
                continue
            if relative.as_posix().startswith(ENGINE):
                preserved.append(str(relative))
                continue
            if relative == Path('.codex/config.toml') and old_manifest is None:
                raise ValueError('Zastano wlasny .codex/config.toml. Scal ustawienia '
                                 'recznie z toolboxem; instalator nie nadpisuje obcej konfiguracji.')
            if relative not in (Path('AGENTS.md'), POINTER) and not update:
                preserved.append(str(relative))
                continue
        changes[relative] = data
    receipt = {'format': 1, 'source': str(source),
               'files': sorted(path.as_posix() for path in payload), 'preserved': preserved}
    manifest_data = (json.dumps(receipt, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    if not (project / MANIFEST).exists() or (project / MANIFEST).read_bytes() != manifest_data:
        changes[MANIFEST] = manifest_data
    # All preflight checks finish before backups or writes.
    backup = None
    for relative in changes:
        destination = project / relative
        if destination.exists():
            if backup is None:
                stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
                backup = project / '.codex' / f'toolbox-backup-{stamp}-{uuid.uuid4().hex[:8]}'
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            with saved.open('xb') as out:
                out.write(destination.read_bytes())
    for relative, data in changes.items():
        write_atomic(project / relative, data)
    print(f'Gotowe: {project}\nZrodlo: {source}\nZmieniono: {len(changes)}; '
          f'bez zmian: {len(skipped)}; zachowano lokalne: {len(preserved)}')
    if backup:
        print(f'Backup: {backup}')
    if preserved:
        print('Zachowane lokalne pliki: ' + ', '.join(preserved))
    print('Uruchom codex w katalogu gry. Polecenie: $spolszcz lub $spolszcz-kontynuuj.')
    return {'changed': len(changes), 'backup': backup, 'preserved': preserved}


def main():
    parser = argparse.ArgumentParser(description='Instaluj lokalny toolbox Codex CLI (Python 3.11+).')
    parser.add_argument('--projekt', required=True, type=Path)
    parser.add_argument('--aktualizuj', action='store_true')
    parser.add_argument('--zmien-zrodlo', action='store_true', help='Jawnie zaakceptuj nowa sciezke toolboxa')
    args = parser.parse_args()
    try:
        install(args.projekt, update=args.aktualizuj, change_source=args.zmien_zrodlo)
    except (OSError, ValueError) as error:
        print(f'Blad: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
