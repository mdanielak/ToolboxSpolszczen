#!/usr/bin/env python3
"""Local Codex installer. Python 3.11+, stdlib only; no network/model calls."""
from pathlib import Path
import sys
import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolbox_install_common import (  # noqa: E402
    END as END,
    ENGINE as ENGINE,
    START as START,
    Profile,
    agent_document as agent_document,
    check_path,
    main as run_main,
    tree_files,
    write_atomic,
)
import toolbox_install_common as common  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path('.codex/toolbox-manifest.json')
POINTER = Path('.codex/TOOLBOXSPOLSZCZEN.txt')
CONFIG = Path('.codex/config.toml')


def codex_files(source):
    """Konfiguracja Codex: najpierw .codex/ toolboxa, zapasowo providers/codex/."""
    provider = source / 'providers/codex'
    use_provider = (provider / 'agents').is_dir() and not (source / '.codex/agents').is_dir()
    agents_base = provider / 'agents' if use_provider else source / '.codex/agents'
    files = tree_files(agents_base, Path('.codex/agents'))
    for short in ('config.toml', 'workflow.md'):
        candidate = source / '.codex' / short
        if not candidate.is_file():
            candidate = provider / short
        check_path(candidate)
        files[Path('.codex') / short] = candidate.read_bytes()
    tomllib.loads(files[CONFIG].decode('utf-8'))
    for relative, data in files.items():
        if relative.parent == Path('.codex/agents') and relative.suffix == '.toml':
            tomllib.loads(data.decode('utf-8'))
    return files


PROFILE = Profile(
    label='',
    manifest=MANIFEST,
    pointer=POINTER,
    backup_root=Path('.codex'),
    protected=CONFIG,
    agents_source=Path('providers/codex/AGENTS.md'),
    project_dirs=(Path('.codex'), Path('.agents'), Path('.agents/skills'), Path('.codex/agents')),
    extra_files=codex_files,
    finish_hint='Uruchom codex w katalogu gry. Polecenie: $spolszcz lub $spolszcz-kontynuuj.',
)


def install(project, *, source=ROOT, update=False, change_source=False):
    # Zapis przez globalna nazwe modulu, aby testy mogly podmienic write_atomic.
    return common.install(PROFILE, project, source=source, update=update, change_source=change_source,
                          write=lambda path, data: write_atomic(path, data))


def main():
    return run_main('Instaluj lokalny toolbox Codex CLI (Python 3.11+).', install)


if __name__ == '__main__':
    raise SystemExit(main())
