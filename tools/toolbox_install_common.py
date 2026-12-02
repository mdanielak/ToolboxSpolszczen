"""Wspolny rdzen instalatorow toolboxa (Codex, Antigravity, Claude Code). Python 3.11+, stdlib.

Kazdy instalator opisuje roznice w obiekcie Profile; tu jest cala logika:
kontrola sciezek, wskaznik zrodla, manifest, ochrona lokalnych plikow,
backup przed zapisem i zapis atomowy.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
from typing import Callable
import uuid

START = '<!-- ToolboxSpolszczen: begin -->'
END = '<!-- ToolboxSpolszczen: end -->'
ENGINE = '.agents/skills/game-recon/references/engines/'
SKILLS = Path('.agents/skills')
AGENTS_MD = Path('AGENTS.md')


def markers(tag=''):
    if tag:
        return f'<!-- ToolboxSpolszczen:{tag}:begin -->', f'<!-- ToolboxSpolszczen:{tag}:end -->'
    return START, END


@dataclass(frozen=True)
class Profile:
    label: str                 # dopisek po "Gotowe", np. ' (Gemini Antigravity)'
    manifest: Path
    pointer: Path
    backup_root: Path          # katalog projektu na toolbox-backup-*
    protected: Path            # obcej wersji nie nadpisujemy bez manifestu
    agents_source: Path        # wzgledem toolboxa; zapasowo glowny AGENTS.md
    project_dirs: tuple        # katalogi sprawdzane przed zapisem
    provider_dir: Path         # wzgledem toolboxa, np. providers/codex
    provider_files: tuple      # (nazwa w provider_dir, sciezka w projekcie) - pliki wymagane
    provider_trees: tuple      # (podkatalog provider_dir, katalog w projekcie)
    validate: Callable         # {sciezka_w_projekcie: bajty} -> None albo ValueError
    finish_hint: str
    manifest_extra: dict = field(default_factory=dict)
    skills_target: Path = SKILLS   # gdzie w projekcie trafiaja skille (Claude: .claude/skills)
    agents_doc: Path = AGENTS_MD   # plik z blokiem instrukcji (Claude: CLAUDE.md)
    marker_tag: str = ''
    foreign_marker_hints: tuple = ()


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


def tree_files(base, target):
    """Pliki z drzewa base (bez __pycache__/.pyc) mapowane pod target."""
    check_path(base)
    if not base.is_dir():
        raise ValueError(f'Brak sekcji: {base}')
    files = {}
    for path in sorted(base.rglob('*')):
        check_path(path)
        if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
            files[target / path.relative_to(base)] = path.read_bytes()
    return files


def text_lf(data):
    """Pliki konfiguracji providera zawsze z LF: kopia toolboxa z CRLF (Windows, ZIP) daje te same bajty."""
    return data.replace(b'\r\n', b'\n')


def provider_files(profile, source):
    """Pliki providera z toolboxa: drzewa i wymagane pliki, z LF, po walidacji providera."""
    base = source / profile.provider_dir
    files = {}
    for subdir, target in profile.provider_trees:
        files.update(tree_files(base / subdir, target))
    for name, target in profile.provider_files:
        path = base / name
        check_path(path)
        if not path.is_file():
            raise ValueError(f'Brak pliku: {path}')
        files[target] = path.read_bytes()
    files = {relative: text_lf(data) for relative, data in files.items()}
    profile.validate(files)
    return files


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _lines(data):
    return data.decode('utf-8', 'replace').replace('\r\n', '\n').split('\n')


def engine_note_untouched(current, new, installed_hash):
    """Czy kopię notatki w projekcie wolno zaktualizować bez utraty lokalnych lekcji.

    Manifest z sumą: plik niezmieniony od instalacji. Stary manifest bez sumy:
    każda linia kopii występuje w nowej wersji (to tylko starsza wersja).
    """
    if installed_hash:
        return digest(current) == installed_hash
    new_lines = set(_lines(new))
    return all(line in new_lines for line in _lines(current))


def _replace_marker_block(existing, start, end, block, document):
    if existing.count(start) != 1 or existing.count(end) != 1:
        raise ValueError(f'Niejednoznaczne znaczniki toolboxa w {document}')
    first, last = existing.index(start), existing.index(end)
    if first > last:
        raise ValueError(f'Odwrocone znaczniki toolboxa w {document}')
    return first, last, existing[:first] + block.rstrip('\n') + existing[last + len(end):]


def agent_document(existing, instruction, *, marker_tag='', foreign_marker_hints=(), document='AGENTS.md'):
    start, end = markers(marker_tag)
    block = f'{start}\n{instruction.strip()}\n{end}\n'
    if start in existing or end in existing:
        _, _, updated = _replace_marker_block(existing, start, end, block, document)
        return updated
    if marker_tag and (START in existing or END in existing):
        first, last, updated = _replace_marker_block(existing, START, END, block, document)
        legacy_body = existing[first + len(START):last]
        if not any(hint in legacy_body for hint in foreign_marker_hints):
            return updated
    return existing.rstrip() + ('\n\n' if existing.strip() else '') + block


def install(profile, project, *, source, update=False, change_source=False, write=None):
    write = write or write_atomic
    project = Path(os.path.abspath(project))
    source = Path(os.path.abspath(source))
    check_path(project)
    check_path(source)
    if not project.is_dir():
        raise ValueError(f'Projekt musi istniec: {project}')
    if project == source or source.is_relative_to(project) or project.is_relative_to(source):
        raise ValueError('Projekt i toolbox musza byc oddzielnymi drzewami')
    for name in profile.project_dirs:
        check_path(project / name)
    agents_doc = profile.agents_doc
    engine_prefix = (profile.skills_target / 'game-recon/references/engines').as_posix() + '/'
    for special in (profile.manifest, profile.pointer, profile.protected, agents_doc):
        check_path(project / special)
    old_manifest = None
    if (project / profile.manifest).exists():
        old_manifest = json.loads((project / profile.manifest).read_text(encoding='utf-8'))
        if not isinstance(old_manifest, dict) or old_manifest.get('format') != 1:
            raise ValueError('Nieznany format manifestu toolboxa')
    if (project / profile.pointer).exists():
        previous = (project / profile.pointer).read_text(encoding='utf-8').strip()
        if previous != str(source) and not (update and change_source):
            raise ValueError(f'Inne zrodlo: {previous}; nowe: {source}. '
                             'Uzyj --aktualizuj --zmien-zrodlo po sprawdzeniu sciezek.')
    payload = tree_files(source / SKILLS, profile.skills_target)
    payload.update(provider_files(profile, source))
    agents = project / agents_doc
    if agents.exists() and not agents.is_file():
        raise ValueError(f'Konflikt plik/katalog: {agents}')
    agents_src = source / profile.agents_source
    if not agents_src.is_file():
        agents_src = source / AGENTS_MD
    check_path(agents_src)
    instruction = text_lf(agents_src.read_bytes()).decode('utf-8')
    existing_agents = agents.read_text(encoding='utf-8') if agents.exists() else ''
    payload[agents_doc] = agent_document(
        existing_agents,
        instruction,
        marker_tag=profile.marker_tag,
        foreign_marker_hints=profile.foreign_marker_hints,
        document=agents_doc.as_posix(),
    ).encode('utf-8')
    payload[profile.pointer] = (str(source) + '\n').encode('utf-8')
    changes, skipped, preserved = {}, [], []
    installed = (old_manifest or {}).get('engine_hashes', {})
    engine_hashes = {}
    for relative, data in payload.items():
        destination = project / relative
        check_path(destination)
        key = relative.as_posix()
        is_engine = key.startswith(engine_prefix)
        if is_engine:
            engine_hashes[key] = digest(data)
        if destination.exists():
            if not destination.is_file():
                raise ValueError(f'Konflikt plik/katalog: {destination}')
            current = destination.read_bytes()
            if current == data:
                skipped.append(str(relative))
                continue
            # Notatki silników mogą mieć lokalne lekcje: zachowaj je, chyba że
            # plik jest dokładnie tym, co zainstalowaliśmy (albo tylko starszą wersją).
            if is_engine and not engine_note_untouched(current, data, installed.get(key)):
                preserved.append(str(relative))
                if key in installed:
                    engine_hashes[key] = installed[key]
                else:
                    del engine_hashes[key]
                continue
            if relative == profile.protected and old_manifest is None:
                raise ValueError(f'Zastano wlasny {profile.protected.as_posix()}. Scal ustawienia '
                                 'recznie z toolboxem; instalator nie nadpisuje obcej konfiguracji.')
            if relative not in (agents_doc, profile.pointer) and not update:
                preserved.append(str(relative))
                if is_engine:
                    engine_hashes[key] = installed.get(key, digest(current))
                continue
        changes[relative] = data
    receipt = {'format': 1, **profile.manifest_extra, 'source': str(source),
               'files': sorted(path.as_posix() for path in payload), 'preserved': preserved,
               'engine_hashes': dict(sorted(engine_hashes.items()))}
    # Pliki z poprzedniej instalacji, których toolbox już nie ma: nie usuwamy, tylko zgłaszamy,
    # aż znikną (lista zostaje w manifeście).
    old = old_manifest or {}
    orphans = sorted(name for name in (set(old.get('files', [])) | set(old.get('orphans', []))) - set(receipt['files'])
                     if (project / name).is_file())
    if orphans:  # bez pustego pola: manifest starych instalacji zostaje bajt w bajt
        receipt['orphans'] = orphans
    manifest_data = (json.dumps(receipt, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    manifest_path = project / profile.manifest
    if not manifest_path.exists() or manifest_path.read_bytes() != manifest_data:
        changes[profile.manifest] = manifest_data
    # Wszystkie kontrole koncza sie przed backupem i zapisem.
    backup = None
    for relative in changes:
        destination = project / relative
        if destination.exists():
            if backup is None:
                stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
                backup = project / profile.backup_root / f'toolbox-backup-{stamp}-{uuid.uuid4().hex[:8]}'
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            with saved.open('xb') as out:
                out.write(destination.read_bytes())
    for relative, data in changes.items():
        write(project / relative, data)
    print(f'Gotowe{profile.label}: {project}\nZrodlo: {source}\nZmieniono: {len(changes)}; '
          f'bez zmian: {len(skipped)}; zachowano lokalne: {len(preserved)}')
    if backup:
        print(f'Backup: {backup}')
    if preserved:
        print('Zachowane lokalne pliki: ' + ', '.join(preserved))
    if orphans:
        print('Pliki usunięte z toolboxa (instalator ich nie kasuje; usuń ręcznie, jeśli zbędne): '
              + ', '.join(orphans))
    print(profile.finish_hint)
    return {'changed': len(changes), 'backup': backup, 'preserved': preserved, 'orphans': orphans}


def installer(profile, default_source):
    """Funkcja instalacji jednego providera; `write` to adapter zapisu (testy podają własny)."""
    def install_provider(project, *, source=default_source, update=False, change_source=False, write=None):
        return install(profile, project, source=source, update=update, change_source=change_source, write=write)
    return install_provider


def main(description, install_fn):
    import argparse
    import sys
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--katalog-gry', '--projekt', dest='projekt', required=True, type=Path,
                        help='katalog gry (instalacja gry z oryginałami); --projekt to dawna nazwa')
    parser.add_argument('--aktualizuj', action='store_true')
    parser.add_argument('--zmien-zrodlo', action='store_true', help='Jawnie zaakceptuj nowa sciezke toolboxa')
    args = parser.parse_args()
    try:
        install_fn(args.projekt, update=args.aktualizuj, change_source=args.zmien_zrodlo)
    except (OSError, ValueError) as error:
        print(f'Blad: {error}', file=sys.stderr)
        return 1
    return 0
