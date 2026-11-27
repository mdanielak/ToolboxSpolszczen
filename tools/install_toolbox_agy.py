#!/usr/bin/env python3
"""Local Gemini Antigravity (agy CLI / IDE) installer. Python 3.11+, stdlib only; no network/model calls."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolbox_install_common import (  # noqa: E402
    ENGINE as ENGINE,
    Profile,
    agent_document as agent_document,
    check_path,
    main as run_main,
    write_atomic,
)
import toolbox_install_common as common  # noqa: E402

START, END = common.markers('antigravity')
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path('.agents/toolbox-manifest.json')
POINTER = Path('.agents/TOOLBOXSPOLSZCZEN.txt')
SUBAGENTS = Path('.agents/subagents.json')
WORKFLOW = Path('.agents/workflow.md')


def validate_subagents(raw_bytes):
    cfg = json.loads(raw_bytes.decode('utf-8'))
    if not isinstance(cfg, dict) or cfg.get('format') != 1:
        raise ValueError('Nieprawidlowy format .agents/subagents.json')
    if cfg.get('max_concurrent_writers') != 1:
        raise ValueError('Wymagany max_concurrent_writers == 1 w .agents/subagents.json')
    roles = cfg.get('subagents')
    if not isinstance(roles, dict):
        raise ValueError('Brak sekcji subagents w .agents/subagents.json')
    for required in ('translator', 'fonts', 'reviewer', 'helper'):
        role = roles.get(required)
        if not isinstance(role, dict) or role.get('Name') != required:
            raise ValueError(f'Brak lub bledna definicja roli: {required}')
        if role.get('EnableSubagentTools') is not False:
            raise ValueError(f'Rola {required} nie moze delegowac dalej (EnableSubagentTools musi byc false)')
        if not role.get('SystemPrompt') or not role.get('Description'):
            raise ValueError(f'Rola {required} wymaga Description oraz SystemPrompt')


def agy_files(source):
    """Konfiguracja Antigravity z providers/antigravity/ toolboxa."""
    provider = source / 'providers/antigravity'
    files = {}
    for relative in (SUBAGENTS, WORKFLOW):
        path = provider / relative.name
        check_path(path)
        if not path.is_file():
            raise ValueError(f'Brak pliku: {path}')
        files[relative] = path.read_bytes()
    validate_subagents(files[SUBAGENTS])
    return files


PROFILE = Profile(
    label=' (Gemini Antigravity)',
    manifest=MANIFEST,
    pointer=POINTER,
    backup_root=Path('.agents'),
    protected=SUBAGENTS,
    agents_source=Path('providers/antigravity/AGENTS.md'),
    project_dirs=(Path('.agents'), Path('.agents/skills'), WORKFLOW),
    extra_files=agy_files,
    finish_hint='Uruchom agy (lub Antigravity IDE) w katalogu gry. Skill: spolszcz lub spolszcz-kontynuuj.',
    manifest_extra={'platform': 'gemini-antigravity'},
    marker_tag='antigravity',
    foreign_marker_hints=('# ToolboxSpolszczen — Codex CLI',),
)


def install(project, *, source=ROOT, update=False, change_source=False):
    # Zapis przez globalna nazwe modulu, aby testy mogly podmienic write_atomic.
    return common.install(PROFILE, project, source=source, update=update, change_source=change_source,
                          write=lambda path, data: write_atomic(path, data))


def main():
    return run_main('Instaluj lokalny toolbox Gemini Antigravity (Python 3.11+).', install)


if __name__ == '__main__':
    raise SystemExit(main())
