# ToolboxSpolszczen dla Gemini Antigravity (`agy` CLI / IDE / 2.0)

Przygotowane dla **Gemini Antigravity** (`agy` CLI oraz Antigravity IDE / 2.0).
Wymaga zalogowanego środowiska Antigravity oraz Pythona 3.11+ do instalatora i narzędzi autora.
Gracz nie potrzebuje Pythona.

## Instalacja

Windows PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-AGY.ps1 --projekt "C:\Gry\Nazwa Gry"
Set-Location -LiteralPath "C:\Gry\Nazwa Gry"
agy
```

Linux / Steam Deck:

```sh
sh ./INSTALUJ-TOOLBOX-AGY.sh --projekt "/sciezka/do/gry"
cd "/sciezka/do/gry"
agy
```

Instalacja tworzy lokalne `.agents/skills/`, `.agents/subagents.json`, `.agents/workflow.md`,
wskaźnik źródła `.agents/TOOLBOXSPOLSZCZEN.txt` i manifest `.agents/toolbox-manifest.json`.
Instrukcje dodaje do wydzielonego bloku w `AGENTS.md`, zachowując własną treść użytkownika.
Nie instaluje pakietów, nie zmienia globalnego `~/.gemini` i nie dotyka zasobów gry,
istniejącego `.codex` ani `.opencode`.
Przy własnym, różnym `.agents/subagents.json` bez manifestu kończy przed zapisem:
scal ustawienia z plikiem toolboxa i ponów instalację.

W `agy` (lub czacie Antigravity IDE) wywołaj skill **`spolszcz`** (np. wpisując `$spolszcz` lub `spolszcz`).

| Skill | Działanie |
|---|---|
| `spolszcz` | Pełny proces nowego spolszczenia |
| `spolszcz-kontynuuj` | Wznowienie bez powtarzania gotowego przekładu |
| `spolszcz-review` | Raport propozycji lub rozstrzygnięcie decyzji z rundy |
| `spolszcz-migruj-bepinex` | Nowy ZIP BepInEx z istniejącego PL |
| `spolszcz-header-jpg` | Same grafiki wydania (z udziałem `image-generator` lub fallbacku Pillow) |
| `spolszcz-lekcje` | Sprawdzone lekcje do centralnego toolboxa |

## Role subagentów i sekwencyjność

Definicje subagentów znajdują się w `.agents/subagents.json`. Orchestrator rejestruje je przez
`define_subagent` (z twardą blokadą `EnableSubagentTools: false` i `EnableMCPTools: false`)
oraz wywołuje przez `invoke_subagent` z `Workspace: "inherit"`:

| Rola | Model (`invoke_subagent`) | Zapis | Przeznaczenie |
|---|---|---|---|
| **Orchestrator** (główna sesja) | **Gemini 4 Hydrogen** (wybierz przy starcie `agy`) | Tak | Rekonesans, ekstrakcja, glosariusz, integracja, kompilacja BepInEx/delty, wydanie ZIP |
| **`fonts`** | `pro` (Gemini 4 Argon) | Tak | Polskie glify (`ąćęłńóśźż`), metryki, atlasy TMP/SDF i ładowanie runtime |
| **`expert`** | `pro` (Gemini 4 Argon), **tylko na żądanie** | Tak | Trudne blokady: nieznany format/archiwum, crash gry, plugin C#/BepInEx po nieudanych próbach |
| **`translator`** | `inherit` (Gemini 4 Hydrogen, low) | Tak | Sekwencyjny przekład EN→PL w **jednej ciągłej sesji (`conversationId` + `send_message`)** |
| **`reviewer`** | `inherit` (Gemini 4 Hydrogen, medium) | Tak | Końcowy przegląd EN↔PL całego zakresu; zapisuje wyłącznie `docs/REVIEW.md` i `docs/review-fixNN.json` |
| **`helper`** | `inherit` (Gemini 4 Hydrogen, low) | Tak | Małe, jednoznaczne poprawki z zatwierdzonego `REVIEW.md` oraz `commit`/`push` na wyraźne polecenie |
| **`research`** (wbudowany) | `inherit` (Gemini 4 Hydrogen, read-only) | Nie | Ciężki statyczny rekonesans wielu dekompilatów C#/IL i zasobów bez obciążania kontekstu orchestratora |
| **`image-generator`** (wbudowany) | Natywny generator | Tak | Opcjonalne rozszerzenie tła 1:1 w `game-header-pl` przed dodaniem flagi PL (z fallbackiem Pillow) |

W danej chwili może działać **maksymalnie jeden subagent zapisujący** (`max_concurrent_writers = 1`).
Po wywołaniu `invoke_subagent` lub `send_message` orchestrator kończy turę i czeka na **reaktywne wybudzenie**
przez system wiadomości Antigravity (bez pętli odpytujących `manage_subagents` i bez `sleep`).
Jeden `translator` obsługuje kolejne partie we własnej sesji i może być wznawiany przez `send_message` po `conversationId`.

## Kalibracja

Tłumaczenie idzie w dwóch etapach: **kalibracja 5–10% gry** (UI + początek gry) → `review-text` tylko tego zakresu → aktualizacja glosariusza i tabeli **Postacie** (formy ty/pan, rodzaj, odmiana) → bramka 1 (font, poprawki i wnioski kalibracji) → reszta gry w tej samej sesji tłumacza, z wnioskami.

## Optymalizacja zużycia tokenów w Antigravity

- **Progressive Disclosure skilli:** Antigravity wstrzykuje na starcie wyłącznie nazwy i krótkie opisy `description` skilli z `.agents/skills/*/SKILL.md`. Pełna treść `SKILL.md`, `.agents/workflow.md` oraz właściwy notes silnika są wczytywane dopiero na odpowiednim etapie.
- **Pojedynczy krótki `AGENTS.md`:** brak duplikowania tych samych reguł w osobnym `GEMINI.md` oszczędza budżet reguł `always_on`.
- **Izolacja ciężkiego rekonesansu w `research`:** przeszukiwanie dużych dekompilatów C#/IL lub setek plików zasobów można oddelegować do wbudowanego subagenta `research`, a do głównej sesji trafia wyłącznie zwięzła tabela dowodów.
- **Bramki decyzyjne przez `ask_question`:** bramka 1 po kalibracji (font, poprawki i wnioski z pierwszych 5–10% gry) oraz wybór rozstrzygnięć dla końcowego `docs/REVIEW.md` korzystają z natywnego narzędzia wyboru `ask_question`, eliminując wielokrotne dopytywanie w czacie.
- **Podglądy w artefaktach:** zrzuty testowe fontów i podglądy headerów mogą być prezentowane w katalogu artefaktów (`<appDataDir>/brain/<conversation-id>`) w karuzeli (`carousel`), bez zaśmiecania repozytorium gry.
- **Walidacja skryptem zamiast czytania całej tabeli przez model:**

```sh
python -B tools/review_tools.py validate
python -B tools/review_tools.py validate 50
python -B tools/review_tools.py validate 20 PIERWSZE_ID OSTATNIE_ID
```

## Recenzja krzyżowa (inny model)

Model, który tłumaczył, ma te same ślepe plamki przy recenzji. Najprostsza recenzja innym modelem:
zainstaluj w tej samej grze drugi toolbox (instalatory `INSTALUJ-TOOLBOX-AGY` / `-CODEX` / `-CLAUDE`
współistnieją w jednym katalogu gry i korzystają z tych samych plików projektu) i uruchom tam
`/spolszcz-review` (pełny przegląd z propozycjami) albo `/ocen-spolszczenie-smart` (ocena na próbce).
Np. tłumaczenie z Gemini Antigravity → recenzja w Claude Code. Raporty mają pole „Recenzent (model)”.

## Aktualizacja i przenoszenie

Uruchom `INSTALUJ-TOOLBOX-AGY.ps1` / `.sh` z `--aktualizuj`. Zmieniane pliki narzędzi otrzymują backup
w `.agents/toolbox-backup-*/`. Własna treść poza blokiem `AGENTS.md`, własne skille oraz lokalne
notesy silników i cases pozostają nienaruszone. Zmiana ścieżki źródłowego toolboxa wymaga
jawnego `--aktualizuj --zmien-zrodlo`.

Wszystkie trzy toolboxy naraz: `INSTALUJ-TOOLBOX-ALL` (`--projekt`, opcjonalnie `--aktualizuj`). Aktualizacja wszystkich gier: `AKTUALIZUJ-WSZYSTKIE-GRY` (biblioteki Steam + `--katalog`; tylko obecne toolboxy, `--podglad` bez zmian) — patrz `README.md`, KROK 4.

## Testy

```sh
python -B -X utf8 -m unittest discover -s tests -p 'test_antigravity*.py'
python -B -X utf8 -m unittest discover -s tests -p 'test_codex*.py'
```
