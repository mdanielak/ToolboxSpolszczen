# ToolboxSpolszczen — Gemini Antigravity (`agy` CLI / IDE) & Codex CLI

To repo narzędzi autora spolszczeń. W grze pracuj w osobnym
`<Gra>_PolishTranslation`, nigdy nie inicjalizuj Git w katalogu gry.

Przy zleceniu spolszczenia aktywuj skill `spolszcz` (`$spolszcz`); wznowienie: `spolszcz-kontynuuj`.
Zasady procesu i subagentów: `.agents/workflow.md` (lub `.codex/workflow.md`) — czytaj
tylko przy pracy nad spolszczeniem, nie przy zwykłym utrzymaniu toolboxa.

Role subagentów w Antigravity (`.agents/subagents.json`):
- Orchestrator (główna sesja) i `translator` (`inherit`, jedna ciągła sesja `conversationId`),
- `fonts` (`pro`), `reviewer` (`inherit`), `helper` (`flash` — małe poprawki i Git na polecenie),
- wbudowany `research` (read-only sandbox do ciężkiego rekonesansu), `image-generator` (header PL).
Tłumaczenie sekwencyjne: jeden `translator`, maksymalnie jeden aktywny writer, brak równoległych zapisów.
Stosuj progressive disclosure: ładuj tylko skill bieżącego etapu i właściwy notes silnika;
nie wczytuj wszystkich przypadków gier, logów ani tabel tekstów. Bramki decyzyjne przez `ask_question`.

Oryginały zachowaj. Test na kopii nie potwierdza działania w grze.
Commit/push tylko na wyraźne polecenie użytkownika. Nie zmieniaj globalnej
konfiguracji (`~/.gemini`, `~/.codex`) ani współdzielonego `.venv` bez zgody.
