# ToolboxSpolszczen — Claude Code (`claude`)

Źródłem prawdy jest ten katalog (`providers/claude/`) i centralne [`.agents/skills/`](../../.agents/skills/).
Wspólny opis kroków instalacji, listy skilli, kalibracji i aktualizacji wszystkich gier: [`README.md`](../../README.md).

## Instalacja i pliki w projekcie

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\instaluj-toolbox.ps1 --claude --katalog-gry "C:\Gry\Nazwa Gry"
```
```sh
sh ./instaluj-toolbox.sh --claude --katalog-gry "/sciezka/do/gry"
```

Instalator zapisuje w folderze gry `.claude/skills/`, `.claude/agents/*.md`, `.claude/workflow.md`, `.claude/TOOLBOXSPOLSZCZEN.txt` i `.claude/toolbox-manifest.json`, a instrukcje dopisuje między znacznikami w `CLAUDE.md`. Nie zmienia `~/.claude`, `.claude/settings*.json`, `.agents`, `.codex` ani `AGENTS.md`. Przy własnym, różnym `.claude/workflow.md` bez manifestu przerywa przed zapisem.

W Claude Code skille wywołujesz przez `/`, np. `/spolszcz`.

## Role subagentów i sekwencyjność

Definicje ról leżą w `.claude/agents/*.md` (`model` i `effort` we frontmatter; wywołanie narzędziem `Agent`, kontynuacja przez `SendMessage`, bramki decyzyjne przez `AskUserQuestion`):

| Rola | Model / effort | Przeznaczenie |
|---|---|---|
| **Orchestrator** | zalecany `opus` | Rekonesans, ekstrakcja, glosariusz, integracja, kompilacja BepInEx, paczka ZIP |
| **`translator`** | `opus` / `medium` | Sekwencyjny przekład w jednej ciągłej sesji (`SendMessage` na kolejne zakresy; w dużych grach nowa sesja na porcję) |
| **`fonts`** | `opus` / `medium` | Polskie glify (FontPL), metryki, atlasy TMP/SDF i ładowanie runtime |
| **`expert`** | `opus` / `high` *(na żądanie)* | Trudne blokady (nieznany format, crash gry, niedziałający plugin) |
| **`reviewer`** | `opus` / `low` | Przegląd EN↔PL (`docs/REVIEW.md`) i końcowe `/ocen-spolszczenie-smart` |
| **`helper`** | `haiku` / `low` | Małe poprawki z zatwierdzonego `REVIEW.md`, `commit`/`push` na wyraźne polecenie |
| **`Explore`** *(wbudowany)* | — | Ciężki rekonesans tylko do odczytu (dekompilaty, duże drzewa zasobów) |

W danej chwili działa **maksymalnie jeden subagent zapisujący**. Subagenci pracują w tle; orchestrator czeka na powiadomienie bez pętli odpytujących.

## Testy

```sh
python -B -X utf8 -m unittest discover -s tests -p 'test_claude*.py'
python -B -X utf8 -m unittest discover -s tests -p 'test_install_all.py'
```
