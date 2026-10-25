---
name: spolszcz-kontynuuj
description: Wznów istniejące spolszczenie od pierwszego nieukończonego etapu bez powtarzania przekładu.
---

Przeczytaj `.agents/workflow.md` (lub `.codex/workflow.md`), `ANALIZA.md`, glosariusz, `docs/POSTEP.md` i status/diff.
Potwierdź stan po stabilnych ID, treści oraz wynikach integracji. Wznów pozostały
zlecony zakres, zachowując dotychczasowe zgody. Jeśli sesja `translator` (`conversationId`) nadal trwa w bieżącej rozmowie, kontynuuj przez `send_message`; w nowej rozmowie powołaj jednego `translator` dla pozostałego zakresu. Nie twórz nowego projektu ani drugiego równoległego tłumacza. Załaduj tylko skill nieukończonego etapu.
