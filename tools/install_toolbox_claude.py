#!/usr/bin/env python3
"""Local Claude Code installer. Python 3.11+, stdlib only; no network/model calls."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import toolbox_install_common as common  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PROVIDER = Path('providers/claude')
MANIFEST = Path('.claude/toolbox-manifest.json')
POINTER = Path('.claude/TOOLBOXSPOLSZCZEN.txt')
WORKFLOW = Path('.claude/workflow.md')
AGENTS_DIR = Path('.claude/agents')
REQUIRED_ROLES = ('translator', 'fonts', 'expert', 'reviewer', 'helper')
MODELS = {'opus', 'sonnet', 'haiku', 'inherit', 'fable'}
EFFORTS = {'low', 'medium', 'high', 'xhigh', 'max'}


def frontmatter(text):
    """Proste pola `klucz: wartosc` z naglowka --- ... --- definicji agenta (LF lub CRLF)."""
    text = text.replace('\r\n', '\n')
    if not text.startswith('---\n') or '\n---\n' not in text[4:]:
        raise ValueError('brak naglowka --- ... ---')
    head, body = text[4:].split('\n---\n', 1)
    fields = {}
    for line in head.splitlines():
        key, sep, value = line.partition(':')
        if sep:
            fields[key.strip()] = value.strip()
    return fields, body


def validate_agent(name, data):
    fields, body = frontmatter(data.decode('utf-8'))
    if fields.get('name') != name:
        raise ValueError(f'Agent {name}: pole name musi byc rowne nazwie pliku')
    if not fields.get('description') or not body.strip():
        raise ValueError(f'Agent {name}: wymagany description i tresc instrukcji')
    if fields.get('model') not in MODELS:
        raise ValueError(f'Agent {name}: nieznany model {fields.get("model")!r}')
    if fields.get('effort') not in EFFORTS:
        raise ValueError(f'Agent {name}: wymagany effort ({", ".join(sorted(EFFORTS))})')
    return fields


def validate(files):
    for name in REQUIRED_ROLES:
        data = files.get(AGENTS_DIR / f'{name}.md')
        if data is None:
            raise ValueError(f'Brak definicji roli: {AGENTS_DIR / name}.md')
        validate_agent(name, data)


PROFILE = common.Profile(
    label=' (Claude Code)',
    manifest=MANIFEST,
    pointer=POINTER,
    backup_root=Path('.claude'),
    protected=WORKFLOW,
    agents_source=PROVIDER / 'CLAUDE.md',
    project_dirs=(Path('.claude'), Path('.claude/skills'), AGENTS_DIR),
    provider_dir=PROVIDER,
    provider_files=(('workflow.md', WORKFLOW),),
    provider_trees=(('agents', AGENTS_DIR),),
    validate=validate,
    finish_hint='Uruchom claude w katalogu gry. Polecenie: /spolszcz, /spolszcz-kontynuuj, na koniec /ocen-spolszczenie-smart.',
    manifest_extra={'platform': 'claude-code'},
    skills_target=Path('.claude/skills'),
    agents_doc=Path('CLAUDE.md'),
)

install = common.installer(PROFILE, ROOT)


def main():
    return common.main('Instaluj lokalny toolbox Claude Code (Python 3.11+).', install)


if __name__ == '__main__':
    raise SystemExit(main())
