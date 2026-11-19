---
name: spolszcz
description: Rozpocznij pełne spolszczenie EN→PL bieżącej gry w Gemini Antigravity lub Codex, z sekwencyjnym tłumaczeniem i końcowym review.
---

Przeczytaj `.agents/workflow.md` (lub `.codex/workflow.md`) znaleziony w katalogu gry lub jego przodkach.
Poprowadź cały zlecony proces od `game-recon`, ładując tylko skill bieżącego etapu (progressive disclosure).
Zarejestruj i wywołuj role z `.agents/subagents.json`: tłumaczenie przekaż jednemu subagentowi `translator` (`inherit` — Gemini 4 Hydrogen, jedna ciągła sesja `conversationId`), fonty `fonts` (`pro` — Gemini 4 Argon), trudne blokady na żądanie `expert` (`pro` — Argon), końcowy przegląd `reviewer` (`inherit` — Hydrogen medium), małe poprawki/Git `helper` (`inherit` — Hydrogen low).
Do bramek decyzyjnych (akceptacja próbki/fontu oraz decyzje po `REVIEW.md`) używaj `ask_question`.
Po każdej partii kontynuuj bez prośby o „kontynuuj”; zachowaj wymagane akceptacje i zakaz równoległych zapisów.
Domyślny zakres: wszystkie teksty gracza, także dialogi i teksty poza locale.
