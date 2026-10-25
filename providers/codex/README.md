# ToolboxSpolszczen — Provider: Codex CLI

Ten katalog (`providers/codex/`) przechowuje konfigurację specyficzną dla **Codex CLI**:
- `config.toml` — model i limit wątków głównej sesji (`gpt-6-sol` medium), instalowane do `<gra>/.codex/config.toml`.
- `agents/*.toml` — definicje ról (`translator`, `fonts`, `reviewer`, `helper`), instalowane do `<gra>/.codex/agents/`.
- `workflow.md` — proces spolszczenia dla Codex CLI, instalowany do `<gra>/.codex/workflow.md`.
- `AGENTS.md` — zwięzły blok reguł dla Codex CLI.

Wspólne skille, szablony i baza wiedzy silników/gier znajdują się w centralnym [`.agents/skills/`](../../.agents/skills/).
Pełna instrukcja: [`README-CODEX.md`](../../README-CODEX.md).
