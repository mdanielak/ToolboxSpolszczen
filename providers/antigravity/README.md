# ToolboxSpolszczen — Gemini Antigravity (`agy` CLI / IDE / 2.0)

Źródłem prawdy jest ten katalog (`providers/antigravity/`) i centralne [`.agents/skills/`](../../.agents/skills/).
Wspólny opis kroków instalacji, listy skilli, kalibracji i aktualizacji wszystkich gier: [`README.md`](../../README.md).

## Instalacja i pliki w projekcie

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\instaluj-toolbox.ps1 --agy --katalog-gry "C:\Gry\Nazwa Gry"
```
```sh
sh ./instaluj-toolbox.sh --agy --katalog-gry "/sciezka/do/gry"
```

Instalator zapisuje w folderze gry `.agents/skills/`, `.agents/subagents.json`, `.agents/workflow.md`, `.agents/TOOLBOXSPOLSZCZEN.txt` i `.agents/toolbox-manifest.json`, a instrukcje dopisuje między znacznikami `<!-- ToolboxSpolszczen:antigravity:begin -->` / `end` w `AGENTS.md` (współistnieje bezpiecznie z `.codex` i `.claude`). Przy własnym, różnym `.agents/subagents.json` bez manifestu przerywa przed zapisem.

W `agy` wywołaj `$spolszcz` (lub wpisz `spolszcz`).

## Role subagentów i sekwencyjność

Orchestrator rejestruje role z `.agents/subagents.json` przez `define_subagent` (`EnableSubagentTools: false`, `EnableMCPTools: false`) i wywołuje je przez `invoke_subagent` (`Workspace: "inherit"`):

| Rola | Model (`invoke_subagent`) | Zapis | Przeznaczenie |
|---|---|---|---|
| **Orchestrator** | **Gemini 4 Hydrogen** | Tak | Rekonesans, ekstrakcja, glosariusz, integracja, kompilacja BepInEx, paczka ZIP |
| **`fonts`** | `pro` (**Gemini 4 Argon**) | Tak | Polskie glify (FontPL), metryki, atlasy TMP/SDF i ładowanie runtime |
| **`expert`** | `pro` (**Gemini 4 Argon**, tylko na żądanie) | Tak | Trudne blokady (nieznany format, crash gry, niedziałający plugin) |
| **`translator`** | `inherit` (**Gemini 4 Hydrogen**) | Tak | Sekwencyjny przekład w jednej ciągłej sesji (`conversationId` + `send_message`; w dużych grach nowa sesja na porcję) |
| **`reviewer`** | `inherit` (**Gemini 4 Hydrogen**) | Tak | Przegląd EN↔PL (`docs/REVIEW.md`, `docs/review-fixNN.json`) i `ocen-spolszczenie-smart` |
| **`helper`** | `flash` | Tak | Małe poprawki z zatwierdzonego `REVIEW.md`, `commit`/`push` na wyraźne polecenie |
| **`research`** *(wbudowany)* | `inherit` (**Gemini 4 Hydrogen**, read-only) | Nie | Ciężki statyczny rekonesans dekompilatów i zasobów |
| **`image-generator`** *(wbudowany)* | Natywny generator | Tak | Opcjonalne rozszerzenie tła 1:1 przy ręcznym `deprecated-spolszcz-header-jpg` |

W danej chwili działa **maksymalnie jeden subagent zapisujący** (`max_concurrent_writers = 1`). Po `invoke_subagent` / `send_message` orchestrator kończy turę i czeka na reaktywne wybudzenie (bez pętli `manage_subagents` i `sleep`).

## Optymalizacje Antigravity

- **Progressive Disclosure:** na starcie ładowane są tylko nazwy i opisy `description` skilli z `.agents/skills/*/SKILL.md`; treść i `.agents/workflow.md` wczytywane są dopiero na właściwym etapie.
- **Pojedynczy krótki `AGENTS.md`:** brak osobnego `GEMINI.md` oszczędza budżet reguł `always_on`.
- **Bramki przez `ask_question` i podglądy w artefaktach:** bramka 1 po kalibracji i decyzje po `REVIEW.md` używają natywnego `ask_question`, a podglądy fontów mogą trafiać do karuzeli w katalogu artefaktów.
- **Walidacja skryptem:** `python -B tools/review_tools.py validate [LIMIT [OD DO]]`.

## Testy

```sh
python -B -X utf8 -m unittest discover -s tests -p 'test_antigravity*.py'
python -B -X utf8 -m unittest discover -s tests -p 'test_install_all.py'
```
