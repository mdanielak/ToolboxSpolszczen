#!/usr/bin/env python3
"""Local Codex installer. Python 3.11+, stdlib only; no network/model calls."""
from pathlib import Path
import sys
import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import toolbox_install_common as common  # noqa: E402

START, END = common.markers('codex')
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path('.codex/toolbox-manifest.json')
POINTER = Path('.codex/TOOLBOXSPOLSZCZEN.txt')
CONFIG = Path('.codex/config.toml')
AGENTS_DIR = Path('.codex/agents')


def validate(files):
    """config.toml i role w .codex/agents/*.toml musza byc poprawnym TOML."""
    for relative, data in files.items():
        if relative == CONFIG or (relative.parent == AGENTS_DIR and relative.suffix == '.toml'):
            tomllib.loads(data.decode('utf-8'))


PROFILE = common.Profile(
    label='',
    manifest=MANIFEST,
    pointer=POINTER,
    backup_root=Path('.codex'),
    protected=CONFIG,
    agents_source=Path('providers/codex/AGENTS.md'),
    project_dirs=(Path('.codex'), Path('.agents'), Path('.agents/skills'), AGENTS_DIR),
    provider_dir=Path('providers/codex'),
    provider_files=(('config.toml', CONFIG), ('workflow.md', Path('.codex/workflow.md'))),
    provider_trees=(('agents', AGENTS_DIR),),
    validate=validate,
    finish_hint='Uruchom codex w katalogu gry. Polecenie: $spolszcz lub $spolszcz-kontynuuj.',
    marker_tag='codex',
    foreign_marker_hints=('# ToolboxSpolszczen — Gemini Antigravity',),
)

install = common.installer(PROFILE, ROOT)


def main():
    return common.main('Instaluj lokalny toolbox Codex CLI (Python 3.11+).', install)


if __name__ == '__main__':
    raise SystemExit(main())
