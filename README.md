# ToolboxSpolszczen — Szybki Start (Gemini Antigravity, Codex CLI, OpenCode)

Centralny zestaw narzędzi, skilli i bazy wiedzy do tworzenia spolszczeń gier (EN→PL).
Wszystkie 3 środowiska korzystają ze wspólnej bazy skilli i wiedzy o silnikach w `.agents/skills/`, a ich konfiguracje są uporządkowane w katalogu `providers/`:
- **[`providers/antigravity/`](providers/antigravity/README.md)** — **Gemini Antigravity (`agy` CLI / IDE)** → [pełna instrukcja](README-ANTIGRAVITY.md)
- **[`providers/codex/`](providers/codex/README.md)** — **Codex CLI (`codex`)** → [pełna instrukcja](README-CODEX.md)
- **[`providers/opencode/`](providers/opencode/README.md)** — **OpenCode (`opencode`)** (oraz osobny branch `opencode`)

> **Wymagania:** Zainstalowany **Python 3.11+** na komputerze autora (do uruchomienia instalatora i skryptów pomocniczych). Gracz instalujący gotowe spolszczenie **nie potrzebuje Pythona**.

---

## KROK 1: Zainstaluj toolbox do folderu gry

Wybierz narzędzie, z którego korzystasz, podmień ścieżkę `"C:\Gry\Nazwa Gry"` na prawdziwy folder gry i wklej komendy do terminala.

### Wariant A: Gemini Antigravity (`agy` CLI / IDE) — zalecany

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-AGY.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry"
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX-AGY.sh --projekt "/sciezka/do/gry"
```

---

### Wariant B: Codex CLI (`codex`)

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-CODEX.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry"
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX-CODEX.sh --projekt "/sciezka/do/gry"
```

---

### Wariant C: OpenCode (`opencode`)

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry"
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/gry"
```

---

## KROK 2: Wejdź do folderu gry i uruchom agenta

Przejdź w terminalu do folderu gry, do którego przed chwilą zainstalowałeś toolbox, i uruchom wybrany program:

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "K:\SteamLibrary\steamapps\common\Nazwa Gry"
agy        # (lub: codex / opencode)
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/gry"
agy        # (lub: codex / opencode)
```

- **Jak wznowić ostatnią rozmowę w `agy` po zamknięciu terminala?**
  Wpisz w katalogu gry:
  ```powershell
  agy -c
  ```
  *(lub konkretne ID rozmowy: `agy --conversation <ID>`, ewentualnie wewnątrz uruchomionego `agy` wpisz `/resume`).*

---

## KROK 3: Co wpisać w czacie agenta?

Po uruchomieniu `agy` lub `codex` w katalogu gry wpisz jedną z poniższych komend (w **OpenCode** zamiast znaku `$` użyj ukośnika `/`, np. `/spolszcz`):

| Co chcesz zrobić? | Co wpisać w `agy` / `codex` | Co wpisać w `opencode` |
|---|---|---|
| **Zacząć nowe spolszczenie od zera** (rekonesans → fonty → próbka → tłumaczenie → review → paczka ZIP) | `$spolszcz` | `/spolszcz` |
| **Kontynuować przerwane spolszczenie** (wczytuje postęp z plików na dysku bez powtarzania gotowych partii) | `$spolszcz-kontynuuj` | `/spolszcz-kontynuuj` |
| **Zrobić końcowy przegląd jakości (`docs/REVIEW.md`)** lub nałożyć wybrane poprawki | `$spolszcz-review` | `/spolszcz-review` |
| **Przepisać stare spolszczenie Unity (delta) na przenośny plugin BepInEx** | `$spolszcz-migruj-bepinex` | `/spolszcz-migruj-bepinex` |
| **Wygenerować tylko grafiki nagłówkowe `_header_PL.jpeg` z polską flagą** | `$spolszcz-header-jpg` | `/spolszcz-header-jpg` |
| **Zapisać lekcje z ukończonej gry do centralnego `ToolboxSpolszczen`** | `$spolszcz-lekcje` | `/spolszcz-lekcje` |

---

## KROK 4: Jak zaktualizować toolbox w grze (po zmianach w `ToolboxSpolszczen`)?

Gdy zaktualizujesz pliki w `I:\ai\ToolboxSpolszczen`, uruchom ten sam skrypt instalacyjny z dopisaną flagą **`--aktualizuj`** (istniejące tłumaczenie gry i lokalne notatki nie zostaną usunięte, a zmieniane pliki narzędzi dostaną automatyczny backup):

**Dla Gemini Antigravity (`agy`):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-AGY.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry" --aktualizuj
```

**Dla Codex CLI (`codex`):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-CODEX.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry" --aktualizuj
```

**Dla OpenCode (`opencode`):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry" --aktualizuj
```
*(Jeśli przeniosłeś `ToolboxSpolszczen` na inny dysk/ścieżkę, w instalatorze AGY/Codex dopisz dodatkowo `--zmien-zrodlo`).*

---

## Tablica ról i modeli

### Gemini Antigravity (`agy` CLI / IDE)

| Rola | Konfiguracja Antigravity | Zapis | Przeznaczenie |
|---|---|---|---|
| **Orchestrator** | Sesja główna (**Gemini 4 Argon Medium**) | Tak | Rekonesans, ekstrakcja, integracja, kompilacja C#/BepInEx, budowa paczki |
| **`fonts`** | `Model: "inherit"` (**Gemini 4 Argon Medium**) | Tak | Polskie znaki, metryki, atlasy TMP/SDF i ładowanie w runtime |
| **`translator`** | `Model: "flash"` (**Gemini 3.8 Flash**, ciągłe `conversationId`) | Tak | Sekwencyjny przekład EN→PL całego zakresu w jednej sesji |
| **`reviewer`** | `Model: "flash"` (**Gemini 3.8 Flash**) | Tak | Końcowy przegląd EN↔PL (`docs/REVIEW.md`) |
| **`helper`** | `Model: "flash"` (**Gemini 3.8 Flash**) | Tak | Małe poprawki z zatwierdzonego review oraz `commit`/`push` na polecenie |
| **`research`** | `Model: "flash"` (**Gemini 3.8 Flash**, read-only) | Nie | Ciężki statyczny rekonesans wielu dekompilatów i zasobów |

### Codex CLI (`codex`)

| Rola | Model | Reasoning |
|---|---|---|
| Orchestrator | `gpt-6-sol` | medium |
| Tłumacz (`translator`) | `gpt-6-sol` | medium |
| Fonty (`fonts`) | `gpt-6-sol` | high |
| Końcowy review (`reviewer`) | `gpt-6-sol` | low |
| Małe poprawki / Git (`helper`) | `gpt-6-luna` | medium |

---

## Szczegóły procesu i narzędzia pomocnicze

### Zasady wydań, migracji i review
- **Preferowany format wydania:**
  - **Unity → portable ZIP BepInEx** (agent sam analizuje grę, programuje plugin C#, kompiluje DLL i dopiero pakuje ZIP).
  - **Inne silniki → instalator delta** (agent sam programuje generator i instalator dostosowany do zasobów gry). Przy technicznej niezgodności stosuj uzasadniony fallback na [instalator kopiujący](.agents/skills/package/templates/copy-installer/README.md).
- **Nagłówki PL (`game-header-pl`):** przed pakowaniem przygotowuje w `package/` header oryginalny i kwadratowy `_header_PL.jpeg` z polską flagą (w Antigravity może użyć `image-generator` lub lokalnego skryptu Pillow `create_header.py`).
- **Przegląd tłumaczenia (`spolszcz-review`):** najpierw zapisuje w `docs/REVIEW.md` tabele propozycji z oceną **zalecana** / **do decyzji**, niczego nie zmieniając. Po Twojej decyzji nakłada przyjęte poprawki i buduje nową paczkę RC.
- **Migracja do BepInEx (`spolszcz-migruj-bepinex`):** odzyskuje dane PL ze sprawdzonego projektu lub patchy delta w odizolowanym katalogu, programuje hooki i fonty w runtime, testuje równoważność i wydaje nowy ZIP obok dotychczasowego instalatora delta.

### Wysyłanie paczki na Steam Deck
Pomocnik autora (Bash + SSH/scp), nie instalator toolboxa ani część ZIP-a gracza:

```sh
bash ./WYSLIJ-NA-DECK.sh "/ścieżka/do/folderu-wydania" --host deck@ADRES_DECKA --install
```

Folder musi zawierać `instaluj.sh`; ZIP najpierw rozpakuj. Bez `--install` następuje wyłącznie transfer. Opcjonalne `--game "/ścieżka/gry/na/Decku"` wskazuje grę zamiast autodetekcji. Szczegóły konfiguracji SSH opisuje [deck.txt](deck.txt).

### Wspólne narzędzia Python autora (opcjonalny `.venv`)
Jeden `<toolbox>/.venv` może obsługiwać wiele projektów: **Pillow** do obróbki obrazów, **fontTools** do odczytu/kontroli fontów i **UnityPy** do zasobów Unity. Zakresy wersji zapisuje [`requirements-tools.txt`](requirements-tools.txt).

**Utworzenie na Windows (PowerShell, wymagany Python 3.12):**
```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-tools.txt
& .\.venv\Scripts\python.exe -m pip check
```

**Utworzenie na Linux / Steam Deck:**
```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements-tools.txt
./.venv/bin/python -m pip check
```

### Sprzątanie kopii testowych
Centralny skrypt autora `SPRZATAJ-PROJEKTY.py` (Linux/Steam Deck, Python 3.10+ i Git) przygotowuje domyślnie **raport bez usuwania**. Zakres, ograniczenia i przykłady: [SPRZATANIE.md](SPRZATANIE.md).

```sh
python3 -B SPRZATAJ-PROJEKTY.py --project "/sciezka/do/repozytorium_spolszczenia"
```
