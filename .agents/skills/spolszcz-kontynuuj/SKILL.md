---
name: spolszcz-kontynuuj
description: Wznów istniejące spolszczenie od pierwszego nieukończonego etapu bez powtarzania przekładu.
---

Przeczytaj `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`), `ANALIZA.md`, glosariusz, `docs/POSTEP.md` i status/diff.
Potwierdź stan po stabilnych ID, treści oraz wynikach integracji. Sprawdź w `POSTEP.md` stan
kalibracji (zakres ID, czy review kalibracji i bramka 1 są zakończone) — bez przejścia bramki 1
nie tłumacz reszty gry. Jeśli `ANALIZA.md` nie ma sekcji „Wykorzystane lekcje” (projekt sprzed indeksu lekcji),
uzupełnij ją raz według `game-recon` (seria, potem ten sam silnik) i pokaż autorowi, zanim ruszysz dalej. Wznów pozostały
zlecony zakres, zachowując dotychczasowe zgody. Jeśli sesja `translator` nadal trwa w bieżącej rozmowie, kontynuuj ją (Antigravity: `send_message` do `conversationId`, Claude Code: `SendMessage` do tego agenta); w nowej rozmowie powołaj jednego `translator` dla pozostałego zakresu. Nie twórz nowego projektu ani drugiego równoległego tłumacza. Załaduj tylko skill nieukończonego etapu.
