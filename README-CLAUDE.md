# ToolboxSpolszczen dla Claude Code (`claude`)

Przygotowane dla **Claude Code** (CLI, aplikacja desktopowa, rozszerzenia IDE).
Wymaga zalogowanego Claude Code oraz Pythona 3.11+ do instalatora i narzędzi autora.
Gracz nie potrzebuje Pythona.

## Instalacja

Windows PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-CLAUDE.ps1 --projekt "C:\Gry\Nazwa Gry"
Set-Location -LiteralPath "C:\Gry\Nazwa Gry"
claude
```

Linux / Steam Deck:

```sh
sh ./INSTALUJ-TOOLBOX-CLAUDE.sh --projekt "/sciezka/do/gry"
cd "/sciezka/do/gry"
claude
```

Instalacja tworzy w katalogu gry `.claude/skills/` (wspólne skille toolboxa), `.claude/agents/`
(role subagentów), `.claude/workflow.md`, wskaźnik źródła `.claude/TOOLBOXSPOLSZCZEN.txt`
i manifest `.claude/toolbox-manifest.json`. Instrukcje dodaje do wydzielonego bloku w `CLAUDE.md`,
zachowując własną treść użytkownika. Nie instaluje pakietów, nie zmienia globalnego `~/.claude`,
`.claude/settings*.json` ani zasobów gry, nie dotyka `.agents`, `.codex` ani `AGENTS.md`.
Przy własnym, różnym `.claude/workflow.md` bez manifestu kończy przed zapisem.

W Claude Code wywołaj skill **`/spolszcz`**.

| Skill | Działanie |
|---|---|
| `/spolszcz` | Pełny proces nowego spolszczenia |
| `/spolszcz-kontynuuj` | Wznowienie bez powtarzania gotowego przekładu |
| `/spolszcz-review` | Raport propozycji lub rozstrzygnięcie decyzji z rundy |
| `/ocen-spolszczenie-smart` | Ocena gotowego spolszczenia 1–10 (jakość tłumaczenia, wierność, klimat, technikalia) do `docs/REVIEW-<data>.md`; uruchamiana też automatycznie na końcu `/spolszcz` |
| `/ocen-spolszczenie-full` | Pełna ocena całego przekładu (drogie): gęstość błędów w każdym obszarze, `docs/REVIEW-<data>-full.md` |
| `/fontpl-v2` | Fonty: sprawdzenie polskich znaków, generowanie tylko brakujących (FontPL) |
| `/font-deprecated` | Dawny skill fontów bez FontPL — tylko na wyraźne polecenie |
| `/spolszcz-migruj-bepinex` | Nowy ZIP BepInEx z istniejącego PL |
| `/spolszcz-header-jpg` | Same grafiki wydania |
| `/spolszcz-lekcje` | Sprawdzone lekcje do centralnego toolboxa |

## Role subagentów i sekwencyjność

Definicje są w `.claude/agents/*.md` (model i effort we frontmatter). Orchestrator wywołuje je
narzędziem `Agent`; podagenci nie delegują dalej.

| Rola | Model / effort | Przeznaczenie |
|---|---|---|
| **Orchestrator** (główna sesja) | zalecany Opus | Rekonesans, ekstrakcja, glosariusz, integracja, kompilacja BepInEx, wydanie ZIP |
| **`translator`** | Opus / medium | Sekwencyjny przekład EN→PL w **jednej ciągłej sesji** (kolejne zakresy przez `SendMessage`) |
| **`fonts`** | Opus / medium | Polskie glify (FontPL), metryki, atlasy TMP/SDF i ładowanie runtime |
| **`expert`** | Opus / high, **tylko na żądanie** | Nieznany format, crash gry, plugin C#/BepInEx po nieudanych próbach |
| **`reviewer`** | Sonnet / medium | Końcowy przegląd EN↔PL (`docs/REVIEW.md`) i ocena `ocen-spolszczenie-smart` |
| **`helper`** | Haiku / low | Małe poprawki z zatwierdzonego `REVIEW.md`, `commit`/`push` na wyraźne polecenie |

W danej chwili działa **maksymalnie jeden subagent zapisujący**. Subagenci pracują w tle;
orchestrator czeka na powiadomienie o wyniku (bez pętli odpytujących). Bramki decyzyjne
(bramka 1 po kalibracji, decyzje po końcowym review) idą przez `AskUserQuestion`.

Tłumaczenie idzie w dwóch etapach: **kalibracja 5–10% gry** (UI + początek gry) → `review-text` tylko tego zakresu → aktualizacja glosariusza i tabeli **Postacie** (formy ty/pan, rodzaj, odmiana) → bramka 1 (font, poprawki i wnioski kalibracji) → reszta gry w tej samej sesji tłumacza, z wnioskami.
Modele zmienisz w frontmatter `.claude/agents/*.md` (np. `model: sonnet` dla tańszego przekładu).

## Oszczędzanie tokenów

- Skille ładują się na żądanie: na starcie Claude widzi tylko ich nazwy i opisy.
- Krótki blok w `CLAUDE.md`; proces w `.claude/workflow.md` czytany tylko przy pracy nad spolszczeniem.
- Ciężki rekonesans tylko do odczytu można zlecić wbudowanemu agentowi `Explore`.
- Walidacja skryptem zamiast czytania całej tabeli przez model:

```sh
python -B tools/review_tools.py validate
python -B tools/review_tools.py validate 20 PIERWSZE_ID OSTATNIE_ID
```

## Recenzja krzyżowa (inny model)

Model, który tłumaczył, ma te same ślepe plamki przy recenzji. Najprostsza recenzja innym modelem:
zainstaluj w tej samej grze drugi toolbox (instalatory `INSTALUJ-TOOLBOX-AGY` / `-CODEX` / `-CLAUDE`
współistnieją w jednym katalogu gry i korzystają z tych samych plików projektu) i uruchom tam
`/spolszcz-review` (pełny przegląd z propozycjami) albo `/ocen-spolszczenie-smart` (ocena na próbce).
Np. tłumaczenie z Gemini Antigravity → recenzja w Claude Code. Raporty mają pole „Recenzent (model)”.

## Aktualizacja i przenoszenie

Uruchom `INSTALUJ-TOOLBOX-CLAUDE.ps1` / `.sh` z `--aktualizuj`. Zmieniane pliki narzędzi otrzymują
backup w `.claude/toolbox-backup-*/`. Własna treść poza blokiem `CLAUDE.md`, własne skille oraz
lokalne notesy silników pozostają nienaruszone. Zmiana ścieżki toolboxa wymaga
`--aktualizuj --zmien-zrodlo`.

Wszystkie trzy toolboxy naraz: `INSTALUJ-TOOLBOX-ALL` (`--projekt`, opcjonalnie `--aktualizuj`). Aktualizacja wszystkich gier: `AKTUALIZUJ-WSZYSTKIE-GRY` (biblioteki Steam + `--katalog`; tylko obecne toolboxy, `--podglad` bez zmian) — patrz `README.md`, KROK 4.

## Testy

```sh
python -B -X utf8 -m unittest discover -s tests -p 'test_claude*.py'
```
