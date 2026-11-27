# ToolboxSpolszczen — Codex CLI

To repo narzędzi autora spolszczeń. W grze pracuj w osobnym
`<Gra>_PolishTranslation`, nigdy nie inicjalizuj Git w katalogu gry.

Przy zleceniu spolszczenia użyj `$spolszcz`; wznowienie: `$spolszcz-kontynuuj`.
Zasady procesu i przekazywania zadań: `.codex/workflow.md` — czytaj tylko przy
pracy nad spolszczeniem, nie przy zwykłym utrzymaniu toolboxa.

Modele: orchestrator i translator `gpt-6.2-sol` medium, fonts `gpt-6.2-sol` high,
reviewer `gpt-6.2-sol` low, helper `gpt-6-luna` medium. Definicje: `.codex/agents/`.
Tłumaczenie sekwencyjne: jeden translator, jeden writer w danej chwili.
Nie deleguj rutynowych odczytów. Ładuj tylko skill bieżącego etapu i właściwy
notes silnika; nie wczytuj wszystkich przypadków gier, logów ani tabel tekstów.

Oryginały zachowaj. Test na kopii nie potwierdza działania w grze.
Commit/push tylko na wyraźne polecenie użytkownika. Nie zmieniaj globalnej
konfiguracji Codex ani współdzielonego venv bez zgody.
