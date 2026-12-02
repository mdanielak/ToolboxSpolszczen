# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

@AGENTS.md

## Czym jest to repo

To **źródło** toolboxa, a nie projekt gry. Instalator kopiuje jego zawartość do katalogu gry, gdzie agent (Antigravity / Codex / Claude Code) wykonuje `/spolszcz`. Dlatego:

- `providers/claude/CLAUDE.md`, `providers/*/AGENTS.md`, `providers/*/workflow.md` i `providers/*/agents/*` to instrukcje dla agenta **w projekcie gry**, a nie dla pracy nad tym repo. Nie stosuj ich tutaj (patrz AGENTS.md: nie ładuj `workflow.md` przy utrzymaniu).
- Skille w `.agents/skills/` są produkcyjne — każda zmiana trafia do gier przy `--aktualizuj`.

## Polecenia

Testy toolboxa (`unittest`, bez pytest), CI: Ubuntu, Python 3.11/3.12:

```sh
python -B -X utf8 -m unittest discover -s tests                         # całość
python -B -X utf8 -m unittest discover -s tests -p 'test_claude*.py'    # jeden plik/wzorzec
python -B -X utf8 -m unittest tests.test_lessons_index.LessonsIndexTests.test_every_case_has_exactly_one_index_row
ruff check --select F,B --line-length 120 tools/ tests/ .agents/skills/  # lint jak w CI
```

Lokalny interpreter z zależnościami: `.venv/Scripts/python.exe` (Windows) / `.venv/bin/python` (`requirements-tools.txt`). Nie zmieniaj `.venv` bez zgody.

**Bezpieczeństwo gier autora:** `--wszystkie-gry` aktualizuje każdą grę z toolboxem w prawdziwych bibliotekach Steama. Testy izolują się przez `TOOLBOX_STEAM_ROOTS=''` (pusta lista korzeni Steama), a `setUp` w `test_install_all.py` najpierw sprawdza w trybie `--podglad`, że nie widzi żadnej gry. Nie usuwaj tego bezpiecznika i nie uruchamiaj `--wszystkie-gry` bez `--podglad` poza katalogiem tymczasowym.

**Końce linii:** `.gitattributes` wymusza LF (poza `*.bat`/`*.cmd`), więc kopia robocza ma LF także przy `core.autocrlf=true`. Pełny zestaw testów przechodzi na Windows; testy wymagające `sh`, dowiązań symbolicznych lub PowerShella są pomijane, gdy system ich nie ma. Starsze kopie toolboxa w grach mogą mieć CRLF — porównując je z repo, używaj `diff --strip-trailing-cr`.

FontPL to osobny podprojekt z własnym CI (`.github/workflows/fontpl.yml`, Python 3.10+):

```sh
cd FontPL && ruff check . && python -m unittest discover -s tests
python run_fontpl.py sprawdz FONT_LUB_KATALOG     # CLI, pełna lista w FontPL/README.md
```

## Architektura

Trzy warstwy, składane przez instalator:

1. **`.agents/skills/<skill>/`** — wspólne skille wszystkich providerów: `SKILL.md` (frontmatter `name`/`description`), `references/*.md` (wiedza ładowana na żądanie), `templates/` (skrypty Python i szablony kopiowane do projektu gry, np. `package/templates/bepinex-portable/build.py`, `spolszcz-review/templates/review_tools.py`). `spolszcz` to orchestrator całego procesu; pozostałe skille to jego etapy (patrz diagram w README.md i `docs/PROCES.md`).
2. **`providers/<antigravity|codex|claude>/`** — jedyne źródło konfiguracji per provider: blok instrukcji (`AGENTS.md`/`CLAUDE.md`) wstawiany między znacznikami do pliku w grze, `workflow.md` (procedura `/spolszcz` z narzędziami danego CLI) oraz role subagentów (`agents/*.md` z `model`/`effort` we frontmatter dla Claude, `agents/*.toml` dla Codexa, `subagents.json` dla Antigravity).
3. **`tools/install_toolbox*.py`** — `instaluj-toolbox.sh`/`.ps1` → `install_toolbox_all.py` (flagi providerów, `--katalog-gry` z aliasem `--projekt`, `--aktualizuj`, `--wszystkie-gry` przez `libraryfolders.vdf`) → `install_toolbox.py` (Codex), `install_toolbox_agy.py`, `install_toolbox_claude.py`. Moduł providera to tylko dane `Profile` (`provider_dir`, `provider_files`, `provider_trees`, `skills_target`, `agents_doc`…) plus walidacja `validate`; całą logikę ma `toolbox_install_common` (`install = common.installer(PROFILE, ROOT)`). Rdzeń czyta pliki providera z LF, zapisuje manifest z hashami, przy aktualizacji robi backup zmienianych plików, notatek silników z lokalnymi dopiskami nie nadpisuje i nigdy nie usuwa plików (pliki, które zniknęły ze źródła, zapisuje w manifeście jako `orphans` i zgłasza przy każdej aktualizacji). Wspólne zachowania testuje `tests/test_install_core.py` (każde dla trzech providerów); pliki `test_<provider>_installer.py` mają tylko testy specyficzne dla providera.

**Baza lekcji** (`.agents/skills/game-recon/references/engines/`): notesy silników (`unity.md`, `gamemaker.md`…), przypadki gier w `cases/<slug>.md`, tabela `cases/INDEX.md` (8 kolumn; format w `cases/FORMAT.md`) i glosariusze w `.agents/skills/glossary/references/<slug>.md`. `tests/test_lessons_index.py` wymusza spójność: każdy przypadek ma dokładnie jeden wiersz w INDEX, wskazane glosariusze istnieją, a każdy przypadek jest linkowany z notesu silnika. Nowy `cases/*.md` wymaga więc wiersza w INDEX i linku w notesie silnika.

## Testy pilnują treści dokumentacji

Wiele testów sprawdza konkretne frazy i spójność w plikach Markdown, nie tylko kod:

- `test_workflow_instructions.py` — wymagane sformułowania we wszystkich trzech `providers/*/workflow.md` i w `package/` (np. „sam napisz, skompiluj i przetestuj plugin”) oraz test struktury: łańcuch etapów `game-recon → … → ocen-spolszczenie-smart` (etapy, bramki i role w nawiasach) musi być identyczny w trzech workflow. Workflow piszemy osobno pod każdy model, ale zmiana etapu wymaga edycji wszystkich trzech.
- `test_claude_installer.py` — modele/effort ról w `providers/claude/agents/*.md` i brak w nich nazw z innych providerów (`Gemini`, `ask_question`, `.agents/workflow.md`…).
- `test_codex_installer.py` — istnienie entrypointów skilli i szablonów pakowania.

Zmiana ról, modeli lub procesu wymaga więc spójnej edycji: `providers/*/agents`, `providers/*/workflow.md`, tabeli ról w `README.md` i `providers/*/README.md`, a potem testów. Zmiany procesu wprowadzaj we wszystkich trzech `workflow.md`, z narzędziami właściwymi dla danego providera.

## Agent skills

### Issue tracker

Zgłoszenia i specyfikacje jako lokalne pliki markdown w `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Pięć domyślnych ról (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`) jako linia `Status:` w pliku zgłoszenia. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` + `docs/adr/` w katalogu głównym (tworzone leniwie). See `docs/agents/domain.md`.
