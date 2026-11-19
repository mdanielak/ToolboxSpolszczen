"""Kopiuje konfigurację ról z katalogów roboczych toolboxa do providers/.

Źródłem prawdy są .agents/ i .codex/ (z nich korzysta toolbox otwarty jako
projekt), a providers/ to kopie, które instalatory przenoszą do gier. Po każdej
zmianie ról, workflow albo definicji agentów uruchom:

    python3 tools/sync_providers.py          # kopiuje
    python3 tools/sync_providers.py --check  # tylko sprawdza (kod 1 przy rozjeździe)

Blok "Role subagentów" w providers/antigravity/AGENTS.md jest przepisywany
z głównego AGENTS.md; reszta tego pliku (wariant tylko dla Antigravity) zostaje.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [
    ('.agents/subagents.json', 'providers/antigravity/subagents.json'),
    ('.agents/workflow.md', 'providers/antigravity/workflow.md'),
    ('.codex/config.toml', 'providers/codex/config.toml'),
    ('.codex/workflow.md', 'providers/codex/workflow.md'),
] + [(f'.codex/agents/{p.name}', f'providers/codex/agents/{p.name}')
     for p in sorted((ROOT / '.codex/agents').glob('*.toml'))]
ROLE_BLOCK = ('Role subagentów w Antigravity', 'Tłumaczenie sekwencyjne')


def role_block(text):
    start, end = text.index(ROLE_BLOCK[0]), text.index(ROLE_BLOCK[1])
    return start, end


def expected_agy_agents():
    root = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
    target = (ROOT / 'providers/antigravity/AGENTS.md').read_text(encoding='utf-8')
    rs, re_ = role_block(root)
    ts, te = role_block(target)
    return target[:ts] + root[rs:re_] + target[te:]


def plan():
    """Lista (ścieżka docelowa, oczekiwana treść) dla wszystkich kopii."""
    out = [(ROOT / dst, (ROOT / src).read_text(encoding='utf-8')) for src, dst in PAIRS]
    out.append((ROOT / 'providers/antigravity/AGENTS.md', expected_agy_agents()))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    stale = [(path, text) for path, text in plan()
             if not path.is_file() or path.read_text(encoding='utf-8') != text]
    for path, text in stale:
        rel = path.relative_to(ROOT)
        if args.check:
            print(f'NIEZSYNCHRONIZOWANE: {rel}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8', newline='')
            print(f'zaktualizowano: {rel}')
    if not stale:
        print('providers/ zgodne ze źródłem')
    return 1 if args.check and stale else 0


if __name__ == '__main__':
    sys.exit(main())
