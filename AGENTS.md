# ToolboxSpolszczen — repozytorium narzędzi autora

To centralne repo narzędzi, skilli i bazy wiedzy do tworzenia spolszczeń gier (`EN→PL`).

- **Wspólne skille i wiedza silników/gier:** `.agents/skills/` (ładowane na żądanie).
- **Konfiguracje providerów (jedyne źródło prawdy):** `providers/antigravity/`, `providers/codex/`, `providers/claude/`.
- **Praca nad grą:** instaluj toolbox skryptem `instaluj-toolbox.sh` / `.ps1` (`--agy`, `--codex`, `--claude` lub `--all`) do katalogu gry i pracuj w osobnym `<Gra>_PolishTranslation`; nigdy nie inicjalizuj Git w katalogu gry.

Przy zwykłym utrzymaniu tego repozytorium nie ładuj `workflow.md` providerów.
Dla Antigravity w projekcie gry role opisuje `providers/antigravity/subagents.json` (`Model: "pro"` dla `fonts` i na żądanie `expert`, `Model: "flash"` dla `helper`, `Model: "inherit"` dla `translator` i `reviewer`, wbudowane `research` i opcjonalny `image-generator`; jeden `translator`, maksymalnie jeden aktywny writer, bramki przez `ask_question`).

Oryginały zachowaj. Test na kopii nie potwierdza działania w grze.
Commit/push tylko na wyraźne polecenie użytkownika. Nie zmieniaj globalnej konfiguracji (`~/.gemini`, `~/.codex`, `~/.claude`) ani współdzielonego `.venv` bez zgody.
