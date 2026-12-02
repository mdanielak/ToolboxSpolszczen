# ToolboxSpolszczen — Codex CLI

Źródłem prawdy jest ten katalog (`providers/codex/`) i centralne [`.agents/skills/`](../../.agents/skills/).
Wspólny opis kroków instalacji, listy skilli, kalibracji i aktualizacji wszystkich gier: [`README.md`](../../README.md).

## Wymagania i instalacja

Wymagany Codex CLI 0.164.0 z dostępem do `gpt-6.2-sol` i `gpt-6-luna` (modele nie są podmieniane automatycznie).

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\instaluj-toolbox.ps1 --codex --katalog-gry "C:\Gry\Nazwa Gry"
```
```sh
sh ./instaluj-toolbox.sh --codex --katalog-gry "/sciezka/do/gry"
```

Instalator zapisuje `.agents/skills/`, `.codex/config.toml`, `.codex/agents/*.toml`, `.codex/workflow.md`, `.codex/TOOLBOXSPOLSZCZEN.txt` i `.codex/toolbox-manifest.json`, a instrukcje dopisuje między znacznikami `<!-- ToolboxSpolszczen:codex:begin -->` / `end` w `AGENTS.md` (współistnieje bezpiecznie z `.agents` Antigravity i `.claude`). Nie zmienia `~/.codex`. Przy własnym, różnym `.codex/config.toml` bez manifestu przerywa przed zapisem.

Uruchamiaj `codex` z katalogu gry (w razie pytania o zaufanie projektu zaakceptuj katalog, aby wczytał `.codex/config.toml`). W CLI wpisz `$spolszcz`; z PowerShella chroń `$` pojedynczym apostrofem: `codex '$spolszcz'`.

## Role i sekwencyjność

- Główna sesja (`.codex/config.toml`): `gpt-6.2-sol` (medium), `agents.max_concurrent_threads_per_session = 1`.
- Role w `.codex/agents/*.toml`: `translator` (`gpt-6.2-sol` medium), `fonts` (`gpt-6.2-sol` high), `reviewer` (`gpt-6.2-sol` low), `helper` (`gpt-6-luna` medium).
- Jeden aktywny wykonawca naraz; orchestrator przekazuje zadanie przez ścieżki, ID i zgody, czeka na wynik i zamyka zakończonego agenta przed kolejną rolą. `translator` utrzymuje jedną sesję między partiami (w dużych grach nowa sesja na porcję).
- Walidacja partii skryptem: `python -B tools/review_tools.py validate [LIMIT [OD DO]]`.

## Testy i referencje

```sh
python -B -X utf8 -m unittest discover -s tests -p 'test_codex*.py'
python -B -X utf8 -m unittest discover -s tests -p 'test_install_all.py'
```

Konfiguracja oparta na [dokumentacji agentów Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) i [referencji konfiguracji](https://learn.chatgpt.com/docs/config-file/config-reference).
