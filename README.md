# ToolboxSpolszczen — Szybki Start (Gemini Antigravity, Codex CLI, Claude Code)

Centralny zestaw narzędzi, skilli i bazy wiedzy do tworzenia spolszczeń gier (EN→PL).
Wszystkie środowiska korzystają ze wspólnej bazy skilli i wiedzy o silnikach w `.agents/skills/`, a ich konfiguracje znajdują się w `providers/`:
- **[`providers/antigravity/`](providers/antigravity/README.md)** — **Gemini Antigravity (`agy` CLI / IDE / 2.0)** *(zalecany)*
- **[`providers/codex/`](providers/codex/README.md)** — **Codex CLI (`codex`)**
- **[`providers/claude/`](providers/claude/README.md)** — **Claude Code (`claude`)**

> **Wymagania:** Zainstalowany **Python 3.11+** na komputerze autora (do instalatora i skryptów pomocniczych). Gracz instalujący gotowe spolszczenie **nie potrzebuje Pythona**.

---

## Przebieg procesu `/spolszcz`

```mermaid
flowchart TD
    subgraph R1 ["Etap 1 — Przygotowanie, fonty i kalibracja"]
        direction LR
        A["1. Przygotowanie
        recon → init → extract → glossary"]
        B["2. Fonty [fonts]
        fontpl-v2: sprawdź PL → FontPL"]
        C["3. Kalibracja 5–10%
        translate → spolszcz-review"]
        G1{{"◆ Bramka 1 (Ty)
        font, próbka, glosariusz"}}
        A --> B --> C --> G1
    end

    subgraph R2 ["Etap 2 — Pełny przekład i końcowy przegląd"]
        direction LR
        D["4. Reszta gry [translator]
        ta sama sesja, z wnioskami
        (duża gra: porcje + review kroczący)"]
        E["5. Integracja
        kopie + walidacja skryptem"]
        F["6. Review [reviewer]
        całość → docs/REVIEW.md"]
        G2{{"◆ Bramka 2 (Ty)
        decyzje po REVIEW.md"}}
        D --> E --> F --> G2
    end

    subgraph R3 ["Etap 3 — Wydanie, lekcje i ocena"]
        direction LR
        H["7. Poprawki [helper]
        integracja + archiwizacja"]
        I["8. Paczka (package)
        ZIP + instalator + CZYTAJ_MNIE"]
        J["9. Lekcje
        spolszcz-lekcje → toolbox"]
        K["10. Ocena [reviewer]
        ocen-spolszczenie-smart (1–10)"]
        H --> I --> J --> K
    end

    R1 --> R2 --> R3

    classDef step fill:#1e293b,stroke:#64748b,color:#f8fafc,stroke-width:1.5px
    classDef agent fill:#1e3a5f,stroke:#38bdf8,color:#f0f9ff,stroke-width:1.5px
    classDef gate fill:#92400e,stroke:#f59e0b,color:#fffbeb,stroke-width:2px
    classDef done fill:#14532d,stroke:#22c55e,color:#f0fdf4,stroke-width:1.5px

    class A,E,H,I,J step
    class B,C,D,F agent
    class G1,G2 gate
    class K done

    style R1 fill:transparent,stroke:#64748b,stroke-dasharray:4 4
    style R2 fill:transparent,stroke:#64748b,stroke-dasharray:4 4
    style R3 fill:transparent,stroke:#64748b,stroke-dasharray:4 4
```

> Szczegółowe diagramy (fonty, kalibracja, pętla wniosków, struktura plików): [docs/PROCES.md](docs/PROCES.md)

---

## KROK 1: Zainstaluj toolbox do folderu gry

Wybierz flagę providera (`--agy`, `--codex`, `--claude`, `--all` albo dowolną kombinację, np. `--agy --claude`), podmień ścieżki i uruchom z katalogu toolboxa:

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "C:\sciezka\do\ToolboxSpolszczen"
powershell -NoProfile -ExecutionPolicy Bypass -File .\instaluj-toolbox.ps1 --agy --katalog-gry "C:\Gry\Nazwa Gry"
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./instaluj-toolbox.sh --agy --katalog-gry "/sciezka/do/gry"
```

| Flaga | Efekt |
|---|---|
| `--agy` | Gemini Antigravity (`.agents/`, izolowany blok `:antigravity:` w `AGENTS.md`) |
| `--codex` | Codex CLI (`.codex/`, `.agents/skills/`, izolowany blok `:codex:` w `AGENTS.md`) |
| `--claude` | Claude Code (`.claude/`, `CLAUDE.md`) |
| `--all` | Wszystkie trzy providery naraz w jednym folderze gry |
| `--katalog-gry <ścieżka>` | Katalog gry, do którego trafia toolbox (dawna nazwa `--projekt` nadal działa) |

---

## KROK 2: Wejdź do folderu gry i uruchom agenta

**Windows (PowerShell):**
```powershell
Set-Location -LiteralPath "C:\Gry\Nazwa Gry"
agy        # (lub: codex, claude)
```

**Linux / Steam Deck:**
```sh
cd "/sciezka/do/gry"
agy        # (lub: codex, claude)
```

- Wznowienie ostatniej rozmowy w `agy`: `agy -c` (albo `agy --conversation <ID>`, ewentualnie `/resume` w otwartej sesji).

---

## KROK 3: Co wpisać w czacie agenta?

W `agy` i `codex` wpisz `$nazwa`, a w `claude` — `/nazwa` (np. `/spolszcz`):

| Co chcesz zrobić? | Komenda (`agy`/`codex` `$…`, `claude` `/…`) |
|---|---|
| **Nowe spolszczenie od zera** (rekonesans → fonty → kalibracja 5–10% z review → reszta → review → paczka ZIP → `ocen-spolszczenie-smart`) | `$spolszcz` |
| **Wznowić przerwane spolszczenie** (wczytuje stan z dysku bez powtarzania gotowych partii) | `$spolszcz-kontynuuj` |
| **Końcowy przegląd jakości (`docs/REVIEW.md`)** lub nałożenie przyjętych poprawek | `$spolszcz-review` |
| **Ocena gotowego spolszczenia 1–10** na próbce ~200 wierszy (`docs/REVIEW-<data>.md`) | `$ocen-spolszczenie-smart` |
| **Pełna ocena całego przekładu 1–10** (gęstość błędów; drogie — przed 1.0 lub gdy smart niepewne) | `$ocen-spolszczenie-full` |
| **Fonty przez FontPL** (sprawdzenie polskich znaków i dorabianie tylko brakujących) | `$fontpl-v2` |
| **Przepisać stare spolszczenie Unity (delta) na przenośny plugin BepInEx** | `$spolszcz-migruj-bepinex` |
| **Zapisać lekcje z ukończonej gry do centralnego `ToolboxSpolszczen`** | `$spolszcz-lekcje` |
| **[DEPRECATED] Fonty dawnym sposobem** (bez FontPL — tylko na wyraźne polecenie) | `$deprecated-fontpl` |
| **[DEPRECATED] Grafiki nagłówkowe `_header_PL.jpeg`** (poza domyślnym procesem; tylko na wyraźne polecenie) | `$deprecated-spolszcz-header-jpg` |

---

## Recenzja krzyżowa (inny model)

Model, który tłumaczył, ma te same ślepe plamki przy recenzji. Zainstaluj w tej samej grze drugi toolbox (np. `--agy --claude` albo `--all`; `AGENTS.md` rozdziela bloki Antigravity i Codexa bez nadpisywania) i uruchom w drugim narzędziu `$spolszcz-review` / `/spolszcz-review` albo `$ocen-spolszczenie-smart` / `/ocen-spolszczenie-smart`. Raporty zapisują pole „Recenzent (model)”.

---

## KROK 4: Aktualizacja toolboxa w grze

Po zmianach w `ToolboxSpolszczen` uruchom ten sam skrypt z flagą **`--aktualizuj`** (istniejące tłumaczenie i lokalne notatki zostają nietknięte, zmieniane pliki narzędzi dostają backup; przy zmianie ścieżki źródła dopisz `--zmien-zrodlo`):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\instaluj-toolbox.ps1 --agy --katalog-gry "C:\Gry\Nazwa Gry" --aktualizuj
```
```sh
sh ./instaluj-toolbox.sh --agy --katalog-gry "/sciezka/do/gry" --aktualizuj
```

**Wszystkie gry naraz (`--wszystkie-gry`):** znajduje gry z toolboxem w bibliotekach Steam (`libraryfolders.vdf`) oraz opcjonalnych katalogach `--katalog` i aktualizuje w każdej tylko już zainstalowane providery (`--podglad` wypisuje listę bez zapisu):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\instaluj-toolbox.ps1 --wszystkie-gry --podglad
powershell -NoProfile -ExecutionPolicy Bypass -File .\instaluj-toolbox.ps1 --wszystkie-gry --katalog "D:\Gry"
```
```sh
sh ./instaluj-toolbox.sh --wszystkie-gry --katalog ~/Workspace
```

Notatki o silnikach i przypadkach gier są aktualizowane tylko wtedy, gdy nie mają lokalnych dopisków (kontrola hashy w manifeście). Instalator nie usuwa plików, które zniknęły ze źródła, ale wypisuje je przy każdej aktualizacji, dopóki nie usuniesz ich ręcznie. `--wszystkie-gry` przy każdej grze pokazuje też notatki zachowane lokalnie (bez aktualizacji).

---

## Lekcje z poprzednich gier

Toolbox uczy się z każdej ukończonej gry (`$spolszcz-lekcje` lub automatycznie na końcu `$spolszcz`):

- **`.agents/skills/game-recon/references/engines/cases/INDEX.md`** — tabela wszystkich gier (studio/seria, silnik, system tekstu, fonty, glosariusz, wynik); na starcie nowej gry agent dopasowuje maks. 3 przypadki.
- **`cases/<gra>.md`** — opis metody, narzędzi, fontów i pułapek; notesy silników (`unity.md`, `gamemaker.md`, `renpy.md`, `unreal.md`, `generic.md`…) linkują wszystkie przypadki.
- **`.agents/skills/glossary/references/<gra>.md`** — glosariusze gier (sequel startuje od glosariusza poprzedniej części).
- Gry anonimowe zapisywane są jako `gra-<silnik>-N.md` (tylko silnik, metody, narzędzia i fonty).

---

## Tablica ról i modeli (podsumowanie)

Szczegóły konfiguracji i narzędzi danego providera: [Antigravity](providers/antigravity/README.md) · [Codex CLI](providers/codex/README.md) · [Claude Code](providers/claude/README.md).

| Rola | Antigravity (`agy`) | Codex CLI (`codex`) | Claude Code (`claude`) |
|---|---|---|---|
| **Orchestrator** | Główna sesja (**Gemini 4 Hydrogen**) | `gpt-6.2-sol` (medium) | `opus` (domyślny) |
| **`translator`** | `inherit` (**Gemini 4 Hydrogen**, ciągła sesja) | `gpt-6.2-sol` (medium) | `opus` (medium, ciągła sesja) |
| **`fonts`** | `pro` (**Gemini 4 Argon**) | `gpt-6.2-sol` (high) | `opus` (medium) |
| **`expert`** *(na żądanie)* | `pro` (**Gemini 4 Argon**) | — | `opus` (high) |
| **`reviewer`** | `inherit` (**Gemini 4 Hydrogen**) | `gpt-6.2-sol` (low) | `opus` (low) |
| **`helper`** | `flash` | `gpt-6-luna` (medium) | `haiku` (low) |
| **Read-only rekonesans** | `research` (`inherit`) | — | `Explore` (wbudowany) |

---

## Szczegóły procesu i narzędzia pomocnicze

### Zasady wydań, migracji i review
- **Format wydania:**
  - **Unity → portable ZIP BepInEx** (agent analizuje grę, pisze plugin C#, kompiluje DLL i pakuje ZIP z instalatorem).
  - **Inne silniki → prosty instalator kopiujący** ([szablon](.agents/skills/package/templates/copy-installer/README.md)): szuka gry (Steam, GOG, Epic), robi kopię oryginałów (odświeżaną, gdy aktualizacja gry nadpisała spolszczenie), przy innej wersji pyta `[T/n]`. Delta tylko wyjątkowo przy bardzo dużych plikach.
- **CZYTAJ_MNIE dla gracza:** jeden szablon bez żargonu `templates/CZYTAJ_MNIE.txt` w `package` (`references/czytaj-mnie.md`).
- **Kalibracja (`spolszcz`):** 5–10% gry (UI + początek) → `spolszcz-review` tego zakresu → aktualizacja glosariusza i tabeli **Postacie** → bramka 1 → reszta gry w tej samej sesji tłumacza. Duże gry (`review_tools.py rozmiar` → `tryb: duża gra`): reszta porcjami, każda w nowej sesji tłumacza, z przeglądem kroczącym nakładanym bez pytania; pozycje „do decyzji” czekają na końcowe review i zgodę użytkownika.
- **Krótkie dokumenty:** po zamkniętej rundzie `tools/archiwizuj_review.py --wykonaj` przenosi nałożone tabele i `review-fixNN.json` do `docs/archiwum/`; `docs/POSTEP.md` trzyma stan bieżący i 3 ostatnie wpisy.
- **Nagłówki PL (`deprecated-spolszcz-header-jpg`):** wyłączone z domyślnego procesu; uruchamiane tylko ręcznie (`$deprecated-spolszcz-header-jpg`).
- **Migracja do BepInEx (`spolszcz-migruj-bepinex`):** odzyskuje dane PL ze starego projektu/delt, buduje plugin i nowy ZIP obok starego instalatora delta.

### Wysyłanie paczki na Steam Deck
Pomocnik autora (Bash + SSH/scp, wymaga rozpakowanego folderu z `instaluj.sh`; szczegóły SSH opisuje lokalny plik `deck.txt` poza repo):

```sh
bash ./WYSLIJ-NA-DECK.sh "/ścieżka/do/folderu-wydania" --host deck@ADRES_DECKA --install
```

### Wspólne narzędzia Python autora (opcjonalny `.venv`)
Jeden `<toolbox>/.venv` obsługuje Pillow, fontTools, UnityPy, `TypeTreeGeneratorAPI` oraz `skia-pathops` i `numpy` dla FontPL ([`requirements-tools.txt`](requirements-tools.txt)):

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-tools.txt
```
```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements-tools.txt
```
