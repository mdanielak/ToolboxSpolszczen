# ToolboxSpolszczen — Claude Code

W grze pracuj w osobnym `<Gra>_PolishTranslation`, nigdy nie inicjalizuj Git w katalogu gry.

Przy zleceniu spolszczenia użyj skilla `/spolszcz`; wznowienie: `/spolszcz-kontynuuj`;
końcowa ocena (1–10, `docs/REVIEW-<data>.md`): `/ocen-spolszczenie-smart`.
Zasady procesu i ról: `.claude/workflow.md` — czytaj tylko przy pracy nad spolszczeniem.

Role (`.claude/agents/`): `translator` (Opus, medium, jedna ciągła sesja), `fonts` (Opus, medium),
`expert` (Opus, high, tylko na żądanie), `reviewer` (Sonnet, medium), `helper` (Haiku, low).
Tłumaczenie sekwencyjne: jeden `translator`, maksymalnie jeden aktywny writer, brak równoległych zapisów.
Ładuj tylko skill bieżącego etapu i właściwy notes silnika; nie wczytuj wszystkich przypadków gier,
logów ani tabel tekstów. Bramki decyzyjne przez `AskUserQuestion`.

Oryginały zachowaj. Test na kopii nie potwierdza działania w grze.
Commit/push tylko na wyraźne polecenie użytkownika. Nie zmieniaj globalnej konfiguracji
(`~/.claude`) ani współdzielonego `.venv` bez zgody.
