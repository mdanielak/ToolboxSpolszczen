# ToolboxSpolszczen — Gemini Antigravity (`agy` CLI / IDE) & Codex CLI

Branch `master` łączy wszystkie środowiska z wydzieloną konfiguracją w katalogu `providers/` (`providers/antigravity/`, `providers/codex/`, `providers/opencode/`) oraz wspólną bazą wiedzy i skilli w `.agents/skills/`:
proces `.agents/workflow.md`, sekwencyjne tłumaczenie w ciągłej sesji (`conversationId` + `send_message`),
delegowanie ciężkiego rekonesansu do `research` oraz bramki decyzyjne przez `ask_question`.
**[Instrukcja Gemini Antigravity →](README-ANTIGRAVITY.md)**

| Rola | Konfiguracja Antigravity | Zapis | Przeznaczenie |
|---|---|---|---|
| Orchestrator | Sesja główna (Gemini 4 Argon Medium) | Tak | Rekonesans, ekstrakcja, integracja, budowa paczki |
| `fonts` | `Model: "inherit"` (Gemini 4 Argon Medium) | Tak | Polskie znaki, metryki, atlasy TMP/SDF i runtime |
| `translator` | `Model: "flash"` (Gemini 3.8 Flash, ciągłe `conversationId`) | Tak | Sekwencyjny przekład EN→PL całego zakresu |
| `reviewer` | `Model: "flash"` (Gemini 3.8 Flash) | Tak | Końcowy przegląd EN↔PL (`docs/REVIEW.md`) |
| `helper` | `Model: "flash"` (Gemini 3.8 Flash) | Tak | Małe poprawki z review oraz `commit`/`push` na polecenie |
| `research` | `Model: "flash"` (Gemini 3.8 Flash, read-only) | Nie | Ciężki statyczny rekonesans dekompilatów i zasobów |

Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-AGY.ps1 --projekt "C:\Gry\Nazwa Gry"`

Linux/Deck: `sh ./INSTALUJ-TOOLBOX-AGY.sh --projekt "/sciezka/do/gry"`

Następnie uruchom `agy` (lub Antigravity IDE) w katalogu gry i wywołaj skill `spolszcz` (`$spolszcz`).

## Wersja Codex CLI

Branch `codex`: natywne skille `.agents/skills/`, role `.codex/agents/`,
sekwencyjne tłumaczenie i końcowy review. **[Instrukcja Codex CLI →](README-CODEX.md)**

| Rola | Model | Reasoning |
|---|---|---|
| Orchestrator | gpt-6-sol | medium |
| Tłumacz | gpt-6-sol | medium |
| Fonty | gpt-6-sol | high |
| Końcowy review | gpt-6-sol | low |
| Małe poprawki / Git na polecenie | gpt-6-luna | medium |

Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX-CODEX.ps1 --projekt "C:\Gry\Nazwa Gry"`

Linux/Deck: `sh ./INSTALUJ-TOOLBOX-CODEX.sh --projekt "/sciezka/do/gry"`

Następnie uruchom `codex` w katalogu gry i wpisz `$spolszcz`.
Instalator wymaga Pythona 3.11+, nie instaluje zależności ani nie zmienia konfiguracji globalnej.
Tylko jeden wykonawca w danej chwili; tłumacz zachowuje sesję między partiami.

## Zachowana wersja OpenCode

Poniższa dokumentacja i instalatory `INSTALUJ-TOOLBOX.ps1/.sh` dotyczą **OpenCode**.
Nie uruchamiaj ich zamiast instalatora z przyrostkiem `-CODEX`.

Wymagane: działający OpenCode z wybranym modelem. Projekt to **istniejący katalog gry**. Toolbox trzymaj w stałym miejscu; instalacja jest lokalna, do `<gra>/.opencode/`.

## 1. Instalacja i uruchomienie

W terminalu (Linux / Steam Deck), podmień ścieżki:

```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/gry"
cd "/sciezka/do/gry"
opencode
```

W OpenCode wpisz:

```text
/spolszcz
```

Wznowienie istniejącego spolszczenia: `/spolszcz-kontynuuj`. **Migracja gotowego spolszczenia Unity z instalatora delta do BepInEx** (bez ponownego tłumaczenia): `/spolszcz-migruj-bepinex`. Możesz podać ścieżkę do projektu/paczki i dodatkowe wskazówki w argumentach komendy. Po instalacji lub aktualizacji skrypt wypisuje **listę komend rzeczywiście obecnych w `<gra>/.opencode/commands/`**, łącznie z migracją i komendami własnymi projektu.

Przed pakowaniem `game-header-pl` przygotowuje w `package/` header oryginalny i kwadratowy `_header_PL.jpeg` z polską flagą. Same grafiki, bez budowy paczki: `/spolszcz-header-jpg` (opcjonalnie dopisz ścieżkę projektu lub wskazówki). Kolejne RC korzystają z gotowych grafik. Gdy brak generatora AI, agent uruchamia lokalny skrypt Pillow (proceduralne dopełnienie tła) i **nadal tworzy** JPEG z flagą; nie zatrzymuje się na braku image-gen. Nie nazywa tego dogenerowaniem AI.

Przegląd gotowego tłumaczenia: `/spolszcz-review`. Najpierw zapisuje w `docs/REVIEW.md` tabele propozycji z oceną **zalecana** / **do decyzji**, niczego nie zmieniając. Po lekturze podaj decyzje, np. `/spolszcz-review przyjmij zalecane; z do decyzji tylko partia 3; odrzuć Scout → Skaut`. Wtedy nakłada przyjęte poprawki i buduje nową paczkę RC.

Preferowany format wydania: **Unity → portable ZIP BepInEx** (agent sam analizuje grę, programuje plugin C#, kompiluje DLL i dopiero pakuje ZIP); **inne silniki → instalator delta** (agent sam programuje generator i instalator dostosowany do zasobów gry). Przy technicznej niezgodności stosuj uzasadniony fallback na istniejący [instalator kopiujący](.opencode/skills/package/templates/copy-installer/README.md). Budowa odbywa się u autora, nie u gracza; wersje Steam/GOG i runtime trzeba faktycznie testować. Agent zakłada, że zgody na prace lokalizacyjne są już udzielone: nie żąda dokumentów ani nie robi kontroli licencji przed pobraniem, edycją i przebudową fontów. Akceptację **wyglądu** fontu odróżnia od pytania o prawo do jego użycia. Publiczny ZIP powinien nadal zawierać wymagane oznaczenia i niepotrzebnie nie dołączać oryginalnych plików fontu. Commit i push wyłącznie na polecenie.

W trybie migracji agent odzyskuje dane PL ze sprawdzonego projektu lub patchy delta w odizolowanym katalogu, programuje hooki i fonty w runtime, testuje równoważność i wydaje **nowy** ZIP. Nie modyfikuje ani nie usuwa dotychczasowego instalatora delta. Samo przełożenie archiwum do BepInEx nie zastępuje kodowania pluginu, dlatego jest to przebudowa integracji specyficzna dla gry; wyjątki techniczne agent musi wykazać. Własne zasoby PL `.bundle` można pakować pod katalogiem pluginu (`<mod>/assets/`) po dodaniu `--allow-pl-bundles`; nie dotyczy to oryginalnych bundli gry. Generator odrzuca kolizje nazw ZIP, także bez rozróżniania wielkości liter, i nie nadpisuje istniejącego `.zip.part`.

Rekonesans, ekstrakcja i końcowy review obejmują również kontrolę tekstów w DLL/kodzie gry. Wyniki trafiają do istniejących dokumentów; nie ma automatycznej podmiany wszystkich stringów. CodeGraph/Graphify pozostają opcjonalną pomocą autora — toolbox nie wymaga ich ani nie uruchamia automatycznie.

## 2. Aktualizacja toolboxa w projekcie

Po uaktualnieniu plików źródłowego toolboxa uruchom w terminalu:

```sh
cd "/sciezka/do/ToolboxSpolszczen"
sh ./INSTALUJ-TOOLBOX.sh --projekt "/sciezka/do/gry" --aktualizuj
```

Zastępowane instrukcje mają backup w `<gra>/.opencode/toolbox-backup-*`; własne notesy silników i przypadki gier pozostają. To aktualizacja narzędzi, **nie spolszczenia w grze**. Następnie uruchom OpenCode z katalogu gry jak wyżej.

**Po zmianie nazwy/przeniesieniu toolboxa:** uruchom instalator z nowego katalogu z `--aktualizuj`. Pokaże zastane i nową ścieżkę oraz zapyta `Nadpisać? [t/N]`, jeśli wymagają podmiany. Wpisz `t`, aby zmienić wskaźnik `<gra>/.opencode/TOOLBOXSPOLSZCZEN.txt` i kontynuować aktualizację; każdy podmieniany wskaźnik trafi do backupu. Enter, `n` lub brak odpowiedzi przerywa bez zmian. Nie przenosi to wiedzy ze starego toolboxa.

**Migracja nazwy wskaźnika:** nowe instalacje tworzą `TOOLBOXSPOLSZCZEN.txt`.
Aktualizacja starszej instalacji dodaje nowy plik i zachowuje istniejący
`PROJEKTSPOLSZCZENAI.txt` dla dawnych instrukcji; w razie zmiany źródła ujednolica
oba po potwierdzeniu. Agent szuka najbliższego katalogu `.opencode` z jedną z tych
nazw. W tym katalogu preferuje nową, a starej używa tylko przy braku nowej — nie
jako obejścia błędnej nowej ścieżki. Rozbieżne ścieżki napraw instalatorem,
nie usuwaj wskaźników w ciemno.

## 3. Learn — zebranie lekcji

W OpenCode uruchomionym w katalogu gry:

```text
/spolszcz-lekcje
```

Lub wskaż konkretny projekt spolszczenia:

```text
/spolszcz-lekcje "/sciezka/do/gry/Nazwa_PolishTranslation"
```

Komenda analizuje projekt bez tłumaczenia i zmieniania gry. Zapisuje lekcje w `<toolbox>/.opencode/skills/game-recon/references/engines/cases/` i w notesie silnika. Źródło zna z `<gra>/.opencode/TOOLBOXSPOLSZCZEN.txt` (stara nazwa jako fallback według sekcji 2); możesz też wskazać je jawnie:

```text
/spolszcz-lekcje --toolbox "/sciezka/do/ToolboxSpolszczen"
```

Gdy centralny zapis jest niemożliwy, zostawia lokalne `docs/ENGINE-CASE.md` i informuje o tym — to nie oznacza dodania lekcji do toolboxa.

## 4. Wysyłanie paczki na Steam Deck

Pomocnik autora (Bash + SSH/scp), nie instalator toolboxa ani część ZIP-a gracza:

```sh
bash ./WYSLIJ-NA-DECK.sh "/ścieżka/do/folderu-wydania" --host deck@ADRES_DECKA --install
```

Folder musi zawierać `instaluj.sh`; ZIP najpierw rozpakuj. Bez `--install` następuje
wyłącznie transfer. Opcjonalne `--game "/ścieżka/gry/na/Decku"` wskazuje grę zamiast
autodetekcji. Każdy transfer ma osobny katalog na Decku i lokalny log; błąd scp
blokuje instalację. Nie ma automatycznego usuwania starych wydań.

Domyślny host to alias SSH `steamdeck` (lub `DECK_HOST`). Własny adres, konfigurację
aliasu i opcjonalne logowanie kluczem opisuje [deck.txt](deck.txt). Helper niczego
nie konfiguruje sam i nie wymaga Pythona. Testy offline nie potwierdzają działania
na rzeczywistym Decku.

## 5. Wspólne narzędzia autora (opcjonalne)

Jeden `<toolbox>/.venv` może obsługiwać wiele projektów: **Pillow** do obróbki
obrazów, **fontTools** do odczytu/kontroli fontów i **UnityPy** do zasobów Unity.
Wymagane zakresy wersji zapisuje
[`requirements-tools.txt`](requirements-tools.txt); dokładne wersje zapisuj w dokumentacji projektu po instalacji. Zależności UnityPy instaluje menedżer pakietów; jeśli nie ma zgodnego wheel, instalacja może wymagać dodatkowych narzędzi kompilacji.
Nie obejmuje Unity Editora, narzędzi systemowych ani zewnętrznego generowania tła AI; lokalny fallback headera wykorzystuje Pillow. Venv
korzysta z zainstalowanego Pythona, nie dostarcza przenośnej instalacji interpretera.
Narzędzia korzystające tylko z biblioteki standardowej nie wymagają venv.

Utworzenie na Linux/Steam Deck (sprawdzone z Pythonem 3.12), z katalogu toolboxa,
**jeśli `.venv` jeszcze nie istnieje**:

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements-tools.txt
./.venv/bin/python -m pip check
```

Windows — odpowiednik w PowerShell (wymagany zainstalowany Python 3.12):

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-tools.txt
& .\.venv\Scripts\python.exe -m pip check
```

Nie trzeba aktywować venv. Przykład uruchomienia narzędzia **z katalogu projektu
spolszczenia**, bez zmiany jego ścieżek roboczych:

```sh
"/sciezka/do/ToolboxSpolszczen/.venv/bin/python" tools/moje_narzedzie.py
```

Agent odnajduje toolbox przez `.opencode/TOOLBOXSPOLSZCZEN.txt`, ze starą nazwą
jako fallback według sekcji 2. Ten sam wskaźnik służy lekcjom i narzędziom — venv
nie potrzebuje osobnego pliku ze ścieżką. Istniejące projekty otrzymują nową nazwę
oraz instrukcje przez `sh INSTALUJ-TOOLBOX.sh --projekt "..." --aktualizuj`
(Windows: odpowiednik PS1). Instalator kopiuje instrukcje, nie venv, i nie
instaluje zależności.

- UnityPy można współdzielić; zachowaj jednak sprawdzone środowiska istniejących
  projektów. Osobny venv jest potrzebny przy konfliktujących wersjach lub innych
  zależnościach. Nie przepinaj automatycznie skryptów i nie mieszaj środowisk przez
  `PYTHONPATH`. Zapis UnityPy sprawdzaj na kopiach przez ponowne otwarcie wyniku.
- Instalacja/aktualizacja wspólnych pakietów wymaga zgody; projekty nie powinny
  samodzielnie zmieniać środowiska używanego przez inne gry. Nie aktualizuj go
  podczas korzystania z niego w innych sesjach. Zmiany wersji zapisz w wymaganiach
  i sprawdź przed wznowieniem pracy projektów.
- Brak venv nie blokuje całego workflow: użyj zgodnego środowiska projektu lub
  zgłoś brak zależności. Nie instaluj niczego automatycznie ani w systemowym Pythonie.
- `.venv` jest ignorowany przez Git, nie trafia do paczek toolboxa ani spolszczeń.
  Gracz nadal nie potrzebuje Pythona. Przy ręcznym tworzeniu ZIP-a toolboxa wyklucz
  `.venv`, zamiast archiwizować cały katalog bez filtrów.
- Po przeniesieniu toolboxa lub zmianie systemu/interpretera odtwórz venv z listy
  wymagań w nowej lokalizacji (istniejącego nie nadpisuj bez sprawdzenia).
  Wskaźniki projektów po przeniesieniu popraw instalatorem zgodnie z sekcją 2.

## Sprzątanie kopii testowych

Centralny skrypt autora `SPRZATAJ-PROJEKTY.py` (Linux/Steam Deck, Python 3.10+ i Git)
przygotowuje domyślnie **raport bez usuwania**. Czyszczenie rozpoznanych kopii testowych
i cache wymaga osobno zatwierdzonego planu; diagnostyka trafia do sprawdzonych archiwów.
Nie czyści paczek wydań, tłumaczeń ani backupów poza zatwierdzonymi kopiami testowymi.
Nie jest instalowany do gier. Zakres, ograniczenia i przykłady: [SPRZATANIE.md](SPRZATANIE.md).

```sh
python3 -B SPRZATAJ-PROJEKTY.py --project "/sciezka/do/repozytorium_spolszczenia"
```

## Windows

W PowerShell, z katalogu toolboxa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\INSTALUJ-TOOLBOX.ps1 --projekt "C:\Gry\Nazwa Gry"
```

Przy aktualizacji dopisz `--aktualizuj`. Następnie przejdź do katalogu gry i uruchom `opencode`; komendy `/spolszcz`, `/spolszcz-kontynuuj`, `/spolszcz-review` i `/spolszcz-lekcje` są takie same.
