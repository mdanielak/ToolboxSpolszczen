# ToolboxSpolszczen dla Codex CLI

Przygotowane dla Codex CLI 0.164.0. Potrzebujesz zalogowanego CLI, dostępu do
`gpt-6-sol` i `gpt-6-luna` oraz Pythona 3.11+ do instalatora i narzędzi autora.
Gracz nie potrzebuje Pythona. Modele nie są zamieniane automatycznie.

## Instalacja

Windows PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-CODEX.ps1 --projekt "C:\Gry\Nazwa Gry"
Set-Location -LiteralPath "C:\Gry\Nazwa Gry"
codex
```

Linux / Steam Deck:

```sh
sh ./INSTALUJ-TOOLBOX-CODEX.sh --projekt "/sciezka/do/gry"
cd "/sciezka/do/gry"
codex
```

Instalacja tworzy lokalne `.agents/skills/`, `.codex/config.toml`,
`.codex/agents/*.toml`, `.codex/workflow.md`, wskaźnik źródła i manifest.
Instrukcje dodaje do wydzielonego bloku w `AGENTS.md`, zachowując własną treść.
Nie pobiera Codex, nie loguje użytkownika, nie instaluje pakietów i nie zmienia
`~/.codex`. Nie dotyka zasobów gry ani istniejącego `.opencode`.
Przy własnym, różnym `.codex/config.toml` bez manifestu kończy przed zapisem:
scal najpierw ustawienia z plikiem toolboxa i ponów instalację. Nie usuwa własnej konfiguracji.

Jeżeli Codex pyta o zaufanie do katalogu, sprawdź i zaakceptuj projekt, aby
wczytał lokalną konfigurację. Nie wymuszamy zaufania ani omijania sandboxa.
Uruchamiaj CLI z katalogu gry, także przy wznowieniu projektu w jej podkatalogu.
Parametry `-m` i `-c` oraz ustawienia zarządzane mogą mieć pierwszeństwo przed
konfiguracją projektu — sprawdź model głównej sesji, jeśli podajesz własne opcje.

W CLI wpisz **`$spolszcz`**. To skill Codex, nie komenda `/spolszcz` OpenCode.
Możesz dopisać ścieżkę gry, zakres lub wskazówki. Z terminala PowerShell:

```powershell
codex '$spolszcz'
```

Pojedyncze cudzysłowy chronią `$` przed rozwinięciem przez shell.

| Skill | Działanie |
|---|---|
| `$spolszcz` | Pełny proces nowego spolszczenia |
| `$spolszcz-kontynuuj` | Wznowienie bez powtarzania gotowego przekładu |
| `$spolszcz-review` | Raport propozycji lub konkretne decyzje z rundy |
| `$spolszcz-migruj-bepinex` | Nowy ZIP BepInEx z istniejącego PL |
| `$spolszcz-header-jpg` | Same grafiki wydania |
| `$spolszcz-lekcje` | Sprawdzone lekcje do centralnego toolboxa |

## Role i sekwencyjność

Orchestrator i translator: Sol medium; fonts: Sol high; reviewer: GPT-6.2 Sol low;
helper: Luna medium. Używamy dokładnie `gpt-6-sol` i `gpt-6-luna`.
Definicje natywnych agentów: `.codex/agents/*.toml`; główna sesja:
`.codex/config.toml`. Nie potrzeba globalnych profili ani osobnych kluczy API
w repozytorium. Uprawnienia wykonawców dziedziczą ograniczenia sesji.

Limit `agents.max_concurrent_threads_per_session = 1` dopuszcza jednego
wykonawcę obok orchestratora. Orchestrator przekazuje zapis, czeka na wynik
i zamyka zakończonego agenta przed kolejną rolą. Jeden translator obsługuje
kolejne partie we własnej sesji; nie ma równoległych tłumaczeń ani review partii
podczas trwającego przekładu. Etapy i przekazanie zadań opisuje `.codex/workflow.md`.
Limit jest techniczny, a zakaz równoległego zapisu rodzica jest instrukcją procesu.

Tłumaczenie idzie w dwóch etapach: **kalibracja 5–10% gry** (UI + początek gry) → `review-text` tylko tego zakresu → aktualizacja glosariusza i tabeli **Postacie** (formy ty/pan, rodzaj, odmiana) → bramka 1 (font, poprawki i wnioski kalibracji) → reszta gry w tej samej sesji tłumacza, z wnioskami.
Po całym
tłumaczeniu i integracji reviewer sprawdza sens/spójność, a skrypty format,
placeholdery i tagi. Review zapisuje propozycje i czeka na zbiorcze decyzje;
nie podmienia automatycznie PL. Finalna paczka powstaje po rozstrzygnięciu rundy.
Commit i push wymagają wyraźnego polecenia; helper nie otrzymuje ogólnego prawa
do commitowania tylko dlatego, że jest przypisany do Git.

## Oszczędzanie tokenów

- Krótki `AGENTS.md`; szczegóły procesu wczytywane dopiero przy spolszczeniu.
- Tylko skill bieżącego etapu, właściwy silnik i pasujące przypadki gier.
- Przekazanie zadania przez ścieżki, ID i zgody, bez kopiowania całej rozmowy.
- Tłumacz zachowuje kontekst scen, glosariusz i tę samą sesję między partiami.
- Brak oddzielnych scoutów, agenta na każdy plik oraz review po każdej partii.
- Walidacja skryptem zamiast ponownego czytania całej tabeli przez model.
- Raporty zawierają liczniki i problemy, bez powtarzania całego EN/PL.
- Końcowy review obejmuje cały zakres; po poprawkach sprawdzane są zmienione
  miejsca z kontekstem, bez ponawiania pełnej rundy bez przyczyny.

Po dopasowaniu adaptera `tools/review_tools.py` do natywnego formatu gry:

```sh
python -B tools/review_tools.py validate
python -B tools/review_tools.py validate 50
python -B tools/review_tools.py validate 20 PIERWSZE_ID OSTATNIE_ID
```

Walidator nie zmienia plików; zgłasza liczniki i ograniczoną listę błędów.
W trakcie tłumaczenia waliduj tylko gotową partię po jednoznacznych granicznych
ID; pełny zakres sprawdź po zakończeniu przekładu. Brakujące lub niejednoznaczne
granice są błędem. Dla formatu z powtarzanymi kluczami dopasuj identyfikację zakresu w adapterze.
`PL==EN` wymaga oceny (np. nazwa własna), nie dowodzi braku tłumaczenia.
Reguły tagów i placeholderów trzeba dostosować do gry. Wynik skryptu nie ocenia
jakości językowej ani działania w runtime. Oszczędności tokenów nie zostały
zmierzone na pełnym spolszczeniu; mniejszy kontekst to założenie projektu.

## Recenzja krzyżowa (inny model)

Model, który tłumaczył, ma te same ślepe plamki przy recenzji. Najprostsza recenzja innym modelem:
zainstaluj w tej samej grze drugi toolbox (instalatory `INSTALUJ-TOOLBOX-AGY` / `-CODEX` / `-CLAUDE`
współistnieją w jednym katalogu gry i korzystają z tych samych plików projektu) i uruchom tam
`/spolszcz-review` (pełny przegląd z propozycjami) albo `/ocen-spolszczenie-smart` (ocena na próbce).
Np. tłumaczenie z Gemini Antigravity → recenzja w Claude Code. Raporty mają pole „Recenzent (model)”.

## Aktualizacja i przenoszenie

Uruchom ten sam instalator z `--aktualizuj`. Różniące się pliki narzędzi zostaną
zastąpione po wykonaniu backupu w `.codex/toolbox-backup-*/`. Własna treść poza
blokiem `AGENTS.md`, własne dodatkowe skille/agenci i istniejące notesy silników
oraz cases pozostają. Nowe przypadki są dodawane. Nie usuwamy starych plików.
Lokalne zmiany w zarządzanym configu/skillach też trafiają do backupu; jeżeli
potrzebujesz ich dalej, scal je po aktualizacji. Aktualizacja nie przebudowuje PL.

Wszystkie trzy toolboxy naraz: `INSTALUJ-TOOLBOX-ALL` (`--projekt`, opcjonalnie `--aktualizuj`). Aktualizacja wszystkich gier: `AKTUALIZUJ-WSZYSTKIE-GRY` (biblioteki Steam + `--katalog`; tylko obecne toolboxy, `--podglad` bez zmian) — patrz `README.md`, KROK 4.

Zmiana ścieżki źródła wymaga jawnego `--aktualizuj --zmien-zrodlo`. Bez tych
opcji odmowa następuje przed zapisem. Stara wersja OpenCode pozostaje obok;
istniejące tłumaczenia wznawiasz przez `$spolszcz-kontynuuj`, bez ponownej ekstrakcji.
Instalacja nie scala automatycznie notesów `.opencode` z nowymi `.agents`:
przenieś potrzebne lekcje świadomie, zachowując aktualne ustalenia projektu.

Zapis pojedynczego pliku jest atomowy; cała instalacja nie jest transakcją.
Po awarii sprawdź backup i ponów aktualizację. Symlinki/junctions w ścieżkach
instalacji są odrzucane. Nie uruchamiaj instalatora równolegle z innym writerem.

## Narzędzia i testy

`requirements-tools.txt`, wspólny `.venv`, `SPRZATAJ-PROJEKTY.py` i helper Deck
zachowują przeznaczenie opisane w README oraz SPRZATANIE.md. Sprzątanie nadal
wymaga Linuxa. Narzędzia Codex korzystają z `.agents/skills/`; `.opencode/` jest
zachowaną wersją poprzedniego workflow, nie źródłem instrukcji nowych agentów.

```sh
python -B -X utf8 -m unittest discover -s tests -p 'test_codex*.py'
```

Testy są offline i używają fikcyjnych projektów. Nie potwierdzają dostępu konta
do modeli ani działania tłumaczenia/fontów w grze.

Konfiguracja oparta na [dokumentacji agentów Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents)
i [referencji konfiguracji](https://learn.chatgpt.com/docs/config-file/config-reference).
