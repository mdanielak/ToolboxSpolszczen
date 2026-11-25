# ToolboxSpolszczen — Szybki Start (Gemini Antigravity, Codex CLI, Claude Code)

Centralny zestaw narzędzi, skilli i bazy wiedzy do tworzenia spolszczeń gier (EN→PL).
Wszystkie środowiska korzystają ze wspólnej bazy skilli i wiedzy o silnikach w `.agents/skills/`, a ich konfiguracje są uporządkowane w katalogu `providers/`:
- **[`providers/antigravity/`](providers/antigravity/README.md)** — **Gemini Antigravity (`agy` CLI / IDE)** → [pełna instrukcja](README-ANTIGRAVITY.md)
- **[`providers/codex/`](providers/codex/README.md)** — **Codex CLI (`codex`)** → [pełna instrukcja](README-CODEX.md)
- **[`providers/claude/`](providers/claude/README.md)** — **Claude Code (`claude`)** → [pełna instrukcja](README-CLAUDE.md)

> **Wymagania:** Zainstalowany **Python 3.11+** na komputerze autora (do uruchomienia instalatora i skryptów pomocniczych). Gracz instalujący gotowe spolszczenie **nie potrzebuje Pythona**.

---

> **Jak działa cały proces (diagramy):** [docs/PROCES.md](docs/PROCES.md)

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

### Wariant C: Claude Code (`claude`)

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-CLAUDE.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry"
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX-CLAUDE.sh --projekt "/sciezka/do/gry"
```

### Wariant D: wszystkie trzy naraz (Antigravity + Codex + Claude Code)

Przydatne do recenzji krzyżowej innym modelem — wszystkie trzy korzystają z tych samych plików projektu.

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-ALL.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry"
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX-ALL.sh --projekt "/sciezka/do/gry"
```

---

## KROK 2: Wejdź do folderu gry i uruchom agenta

Przejdź w terminalu do folderu gry, do którego przed chwilą zainstalowałeś toolbox, i uruchom wybrany program:

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "K:\SteamLibrary\steamapps\common\Nazwa Gry"
agy        # (lub: codex, claude)
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/gry"
agy        # (lub: codex, claude)
```

- **Jak wznowić ostatnią rozmowę w `agy` po zamknięciu terminala?**
  Wpisz w katalogu gry:
  ```powershell
  agy -c
  ```
  *(lub konkretne ID rozmowy: `agy --conversation <ID>`, ewentualnie wewnątrz uruchomionego `agy` wpisz `/resume`).*

---

## KROK 3: Co wpisać w czacie agenta?

Po uruchomieniu `agy`, `codex` lub `claude` w katalogu gry wpisz jedną z poniższych komend (w Claude Code zamiast `$` wpisz `/`, np. `/spolszcz`):

| Co chcesz zrobić? | Co wpisać w `agy` / `codex` (`claude`: `/…`) |
|---|---|
| **Zacząć nowe spolszczenie od zera** (rekonesans → fonty → kalibracja 5–10% z review → tłumaczenie reszty → review → paczka ZIP) | `$spolszcz` |
| **Kontynuować przerwane spolszczenie** (wczytuje postęp z plików na dysku bez powtarzania gotowych partii) | `$spolszcz-kontynuuj` |
| **Zrobić końcowy przegląd jakości (`docs/REVIEW.md`)** lub nałożyć wybrane poprawki | `$spolszcz-review` |
| **Przepisać stare spolszczenie Unity (delta) na przenośny plugin BepInEx** | `$spolszcz-migruj-bepinex` |
| **Wygenerować tylko grafiki nagłówkowe `_header_PL.jpeg` z polską flagą** | `$spolszcz-header-jpg` |
| **Zapisać lekcje z ukończonej gry do centralnego `ToolboxSpolszczen`** | `$spolszcz-lekcje` |
| **Ocenić gotowe spolszczenie w skali 1–10** (jakość, wierność, klimat, technikalia; raport `docs/REVIEW-<data>.md`, uruchamiane też automatycznie na końcu `$spolszcz`) | `$ocen-spolszczenie-smart` |
| **Pełna ocena całego przekładu 1–10** (czyta wszystko, gęstość błędów w każdym obszarze; drogie — przed 1.0 albo gdy ocena smart jest niepewna; raport `docs/REVIEW-<data>-full.md`) | `$ocen-spolszczenie-full` |
| **Fonty dawnym sposobem** (bez FontPL — domyślnie fonty obsługuje `fontpl-v2`) | `$font-deprecated` |

---

## Recenzja krzyżowa (inny model)

Model, który tłumaczył, ma te same ślepe plamki przy recenzji. Najprostsza recenzja innym modelem:
zainstaluj w tej samej grze drugi toolbox (instalatory `INSTALUJ-TOOLBOX-AGY` / `-CODEX` / `-CLAUDE`, albo wszystkie naraz `INSTALUJ-TOOLBOX-ALL`
współistnieją w jednym katalogu gry i korzystają z tych samych plików projektu) i uruchom tam
`/spolszcz-review` (pełny przegląd z propozycjami) albo `/ocen-spolszczenie-smart` (ocena na próbce).
Np. tłumaczenie z Gemini Antigravity → recenzja w Claude Code. Raporty mają pole „Recenzent (model)”.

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

**Dla Claude Code (`claude`):**
```powershell
Set-Location -LiteralPath "I:\ai\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-CLAUDE.ps1 --projekt "K:\SteamLibrary\steamapps\common\Nazwa Gry" --aktualizuj
```

*(Jeśli przeniosłeś `ToolboxSpolszczen` na inny dysk/ścieżkę, dopisz dodatkowo `--zmien-zrodlo`).*

**Wszystkie gry naraz:** `AKTUALIZUJ-WSZYSTKIE-GRY` znajduje gry z toolboxem w bibliotekach Steam
(standardowe miejsca i `libraryfolders.vdf`) i w każdej robi `--aktualizuj` — tylko dla providerów, które
już tam są (nie doinstalowuje brakujących). Gry spoza Steama dodaj przez `--katalog` (katalog gry albo
katalog z grami; można powtórzyć). `--podglad` tylko wypisuje znalezione gry.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\AKTUALIZUJ-WSZYSTKIE-GRY.ps1 --podglad
powershell -NoProfile -ExecutionPolicy Bypass -File .\AKTUALIZUJ-WSZYSTKIE-GRY.ps1 --katalog "D:\Gry"
```
```sh
sh ./AKTUALIZUJ-WSZYSTKIE-GRY.sh --katalog ~/Workspace
```

`INSTALUJ-TOOLBOX-ALL` z `--aktualizuj` aktualizuje (lub doinstalowuje) wszystkie trzy w jednym projekcie.

Notatki o silnikach i przypadkach gier w projekcie są aktualizowane, jeśli nikt ich lokalnie nie zmieniał
(instalator zapamiętuje w manifeście, co zainstalował); lokalne dopiski agenta zostają nietknięte.
Instalator nie usuwa plików, które zniknęły ze źródła.

---

## Lekcje z poprzednich gier

Toolbox uczy się z każdej ukończonej gry (`$spolszcz-lekcje` lub automatycznie na końcu `$spolszcz`):

- **`.agents/skills/game-recon/references/engines/cases/INDEX.md`** — jedna tabela wszystkich gier:
  studio/seria, silnik, system tekstu, renderer fontów, glosariusz, wynik. Na starcie nowej gry agent
  dopasowuje po niej maks. 3 przypadki (ten sam silnik, podobny tekst lub fonty, ta sama seria) i zapisuje
  w `ANALIZA.md`, z czego skorzystał.
- **`cases/<gra>.md`** — opis metody, narzędzi, fontów i pułapek danej gry; notesy silników (`unity.md`,
  `gamemaker.md`, `renpy.md`, `unreal.md`, `generic.md`…) linkują wszystkie przypadki.
- **`.agents/skills/glossary/references/<gra>.md`** — glosariusze gier. Przy sequelu lub grze z tego samego
  uniwersum skill `glossary` startuje od glosariusza poprzedniej części.
- Gry, których tytuł nie ma trafić do toolboxa, zapisywane są jako `gra-<silnik>-N.md` („Gra Ren'Py #1”) —
  tylko silnik, metody, narzędzia i fonty.

---

## Tablica ról i modeli

### Gemini Antigravity (`agy` CLI / IDE)

| Rola | Konfiguracja Antigravity | Zapis | Przeznaczenie |
|---|---|---|---|
| **Orchestrator** | Sesja główna (**Gemini 4 Hydrogen**) | Tak | Rekonesans, ekstrakcja, integracja, kompilacja C#/BepInEx, budowa paczki |
| **`fonts`** | `Model: "pro"` (**Gemini 4 Argon**) | Tak | Polskie znaki, metryki, atlasy TMP/SDF i ładowanie w runtime |
| **`expert`** | `Model: "pro"` (**Gemini 4 Argon**, tylko na żądanie) | Tak | Trudne przypadki, w których orchestrator utknął: format, crash, plugin |
| **`translator`** | `Model: "inherit"` (**Gemini 4 Hydrogen**, low, ciągłe `conversationId`) | Tak | Sekwencyjny przekład EN→PL całego zakresu w jednej sesji |
| **`reviewer`** | `Model: "inherit"` (**Gemini 4 Hydrogen**, medium) | Tak | Końcowy przegląd EN↔PL (`docs/REVIEW.md`) |
| **`helper`** | `Model: "inherit"` (**Gemini 4 Hydrogen**, low) | Tak | Małe poprawki z zatwierdzonego review oraz `commit`/`push` na polecenie |
| **`research`** | `Model: "inherit"` (**Gemini 4 Hydrogen**, read-only) | Nie | Ciężki statyczny rekonesans wielu dekompilatów i zasobów |

### Codex CLI (`codex`)

| Rola | Model | Reasoning |
|---|---|
| Orchestrator | `gpt-6-sol` | medium |
| Tłumacz (`translator`) | `gpt-6-sol` | medium |
| Fonty (`fonts`) | `gpt-6-sol` | high |
| Końcowy review (`reviewer`) | `gpt-6.2-sol` | low |
| Małe poprawki / Git (`helper`) | `gpt-6-luna` | medium |

### Claude Code (`claude`)

| Rola | Model | Effort |
|---|---|---|
| Orchestrator | `opus` | domyślny |
| Tłumacz (`translator`) | `opus` | medium |
| Fonty (`fonts`) | `opus` | medium |
| Ekspert (`expert`, na żądanie) | `opus` | high |
| Końcowy review (`reviewer`) | `sonnet` | medium |
| Małe poprawki / Git (`helper`) | `haiku` | low |

---

## Szczegóły procesu i narzędzia pomocnicze

### Zasady wydań, migracji i review
- **Preferowany format wydania:**
  - **Unity → portable ZIP BepInEx** (agent sam analizuje grę, programuje plugin C#, kompiluje DLL i dopiero pakuje ZIP).
  - **Inne silniki → prosty instalator kopiujący** ([szablon](.agents/skills/package/templates/copy-installer/README.md)): sam znajduje grę (Steam, GOG, Epic), robi kopię oryginałów, pokazuje postęp i log; przy innej wersji gry pyta [T/n] i ostrzega. Delta tylko wyjątkowo, przy bardzo dużych plikach.
- **CZYTAJ_MNIE dla gracza:** jeden szablon bez żargonu `templates/CZYTAJ_MNIE.txt` (instalator kopiujący i BepInEx) w skillu `package`; zasady i gotowe frazy w `references/czytaj-mnie.md`. Budowa paczki sprawdza stopkę autora, sekcję „Znane ograniczenia/decyzje” i brak Markdownu.
- **Kalibracja (`spolszcz`):** **kalibracja 5–10% gry** (UI + początek gry) → `review-text` tylko tego zakresu → aktualizacja glosariusza i tabeli **Postacie** (formy ty/pan, rodzaj, odmiana) → bramka 1 (font, poprawki i wnioski kalibracji) → reszta gry w tej samej sesji tłumacza, z wnioskami.
- **Krótkie dokumenty:** po zamkniętej rundzie review `tools/archiwizuj_review.py --wykonaj` przenosi nałożone tabele i `review-fixNN.json` do `docs/archiwum/` (w `REVIEW.md` zostają stan, wnioski i otwarte rundy); `docs/POSTEP.md` trzyma stan bieżący i 3 ostatnie wpisy.
- **Nagłówki PL (`game-header-pl`):** kwadratowy `_header_PL.jpeg` jak oficjalny key art — scena rozszerzona do 1:1 w stylu gry narzędziem obrazów AI (w Antigravity `image-generator`), a mała flaga Polski (biały u góry) nakładana skryptem `create_header.py` tuż obok tytułu. Bez AI: wersja z rozmytym tłem z tej samej grafiki.
- **Przegląd tłumaczenia (`spolszcz-review`):** najpierw zapisuje w `docs/REVIEW.md` tabele propozycji z oceną **zalecana** / **do decyzji**, niczego nie zmieniając. Po Twojej decyzji nakłada przyjęte poprawki i buduje nową paczkę RC.
- **Migracja do BepInEx (`spolszcz-migruj-bepinex`):** odzyskuje dane PL ze sprawdzonego projektu lub patchy delta w odizolowanym katalogu, programuje hooki i fonty w runtime, testuje równoważność i wydaje nowy ZIP obok dotychczasowego instalatora delta.

### Wysyłanie paczki na Steam Deck
Pomocnik autora (Bash + SSH/scp), nie instalator toolboxa ani część ZIP-a gracza:

```sh
bash ./WYSLIJ-NA-DECK.sh "/ścieżka/do/folderu-wydania" --host deck@ADRES_DECKA --install
```

Folder musi zawierać `instaluj.sh`; ZIP najpierw rozpakuj. Bez `--install` następuje wyłącznie transfer. Opcjonalne `--game "/ścieżka/gry/na/Decku"` wskazuje grę zamiast autodetekcji. Szczegóły konfiguracji SSH opisuje [deck.txt](deck.txt).

### Wspólne narzędzia Python autora (opcjonalny `.venv`)
Jeden `<toolbox>/.venv` może obsługiwać wiele projektów: **Pillow** do obróbki obrazów, **fontTools** do odczytu/kontroli fontów i **UnityPy** do zasobów Unity, a **skia-pathops** i **numpy** dla FontPL (dorabianie polskich liter w fontach). Zakresy wersji zapisuje [`requirements-tools.txt`](requirements-tools.txt).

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
