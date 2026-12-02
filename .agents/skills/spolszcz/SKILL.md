---
name: spolszcz
description: Rozpocznij pełne spolszczenie EN→PL bieżącej gry w Gemini Antigravity, Codex lub Claude Code, z sekwencyjnym tłumaczeniem i końcowym review.
---

Przeczytaj `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`) znaleziony w katalogu gry lub jego przodkach.
Poprowadź cały zlecony proces od `game-recon`, ładując tylko skill bieżącego etapu (progressive disclosure).
Role i ich modele opisuje workflow providera (`.agents/subagents.json`, `.codex/agents/`, `.claude/agents/`): tłumaczenie przekaż jednemu subagentowi `translator` (jedna ciągła sesja; w dużych grach nowa sesja na każdą porcję), fonty `fonts`, trudne blokady na żądanie `expert`, końcowy przegląd `reviewer`, małe poprawki/Git `helper`.
Tłumaczenie idzie w dwóch etapach: **kalibracja 5–10% gry** (UI + początek gry) → `spolszcz-review`
tylko tego zakresu → aktualizacja glosariusza i tabeli Postacie → bramka 1 → reszta w tej samej
sesji tłumacza, z wnioskami z kalibracji.
Do bramek decyzyjnych (bramka 1: font, poprawki i wnioski kalibracji oraz „Wykorzystane lekcje” z `ANALIZA.md`; bramka 2: decyzje po końcowym `REVIEW.md`) używaj narzędzia pytań: pytanie z opcjami (Antigravity: `ask_question`, Claude Code: `AskUserQuestion`).
Na samym końcu, po wydaniu paczki, uruchom `ocen-spolszczenie-smart` (ocena 1–10 do `docs/REVIEW-<data>.md`).
Po każdej partii kontynuuj bez prośby o „kontynuuj”; zachowaj wymagane akceptacje i zakaz równoległych zapisów.
Domyślny zakres: wszystkie teksty gracza, także dialogi i teksty poza locale.
