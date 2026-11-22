---
name: spolszcz-review
description: Zleć końcowe review istniejącego spolszczenia lub nałóż konkretne decyzje użytkownika z poprzedniej rundy.
---

Przeczytaj `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`) i `../review-text/SKILL.md`.
Nową rundę przekaż subagentowi `reviewer`, który zapisuje wyłącznie propozycje i raport `docs/REVIEW.md`.
Po wygenerowaniu raportu zbierz rozstrzygnięcia użytkownika przez pytanie z opcjami (Antigravity: `ask_question`, Claude Code: `AskUserQuestion`) (lub przyjmij decyzje podane w wiadomości).
Rozstrzygnij wpisy i nałóż wyłącznie zaakceptowane poprawki zgodnie z `review-text` (samodzielnie lub przez `helper`). Potem przebuduj integrację i nowy RC.
Nie uruchamiaj ponownie całego tłumaczenia ani pełnego review gotowych partii.
