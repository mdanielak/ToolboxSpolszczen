# Sprzątanie projektów spolszczeń

`SPRZATAJ-PROJEKTY.py` to narzędzie **autora**, uruchamiane centralnie, bez kopiowania do gier lub paczek dla graczy. Wymaga Linuxa (także Steam Deck), Pythona 3.10+ i Git; nie wymaga dodatkowych bibliotek. Windows nie jest obsługiwany w tej wersji.

## 1. Raport — bez usuwania

Z katalogu toolboxa:

```sh
python3 -B SPRZATAJ-PROJEKTY.py --project "/gry/Eastward/Eastward_PolishTranslation"
```

Wskaż **repozytorium spolszczenia**, nie katalog nadrzędny gry ani bibliotekę Steam. Wymagane są zwykłe katalogi `docs/`, `translation/`, `tools/`, `work/` i własne repozytorium Git. Parametr `--project` można powtarzać. Skrypt nie wyszukuje sam projektów ani nie rozszerza zakresu.

Wykluczenie całego projektu:

```sh
python3 -B SPRZATAJ-PROJEKTY.py \
  --project "/gry/Eastward/Eastward_PolishTranslation" \
  --project "/gry/SIMULACRA 2/SIMULACRA2_PolishTranslation" \
  --exclude "/gry/SIMULACRA 2/SIMULACRA2_PolishTranslation"
```

Wykluczenia można powtarzać. Nie ma zakodowanej na stałe listy wykluczonych gier: projekt niewskazany w `--project` pozostaje poza zakresem.

## 2. Zapisz i sprawdź plan

Zapisz plan **poza projektami**, w istniejącym katalogu, pod nową nazwą:

```sh
python3 -B SPRZATAJ-PROJEKTY.py \
  --project "/gry/Eastward/Eastward_PolishTranslation" \
  --plan "$HOME/cleanup-plan.json"
```

Nadal nic nie jest usuwane. Skrypt wypisuje kandydatów, szacowany rozmiar, pominięcia oraz SHA-256 pliku planu. Nie nadpisuje istniejącego planu. JSON zawiera dokładny spis plików i ich metadane.

**Przejrzyj każdą ścieżkę przed akceptacją.** Rozpoznana nazwa katalogu nie dowodzi, że dane są już zbędne. Sprawdź zależności generatorów, potrzebę ponowienia testów oraz nietypowe raporty. Jeżeli jakikolwiek kandydat budzi wątpliwości, nie wykonuj całego planu. Pierwsza wersja nie ma interaktywnego wyboru pojedynczych katalogów.

## 3. Wykonaj zatwierdzony plan

Zatrzymaj testy, budowanie, grę korzystającą z kopii i inne sesje zapisujące w kandydatach. Wstaw **pełny SHA-256 wypisany dla sprawdzonego planu**:

```sh
python3 -B SPRZATAJ-PROJEKTY.py \
  --apply "$HOME/cleanup-plan.json" \
  --confirm "PELNY_SHA256_SPRAWDZONEGO_PLANU" \
  --idle \
  --records "$HOME/cleanup-records"
```

`--idle` oznacza świadome potwierdzenie zatrzymania pracy. Samo `--apply` nie usuwa danych. SHA-256 wiąże zgodę z konkretną treścią planu; nie jest podpisem autora ani dowodem bezpieczeństwa obcego planu. Używaj wyłącznie własnych, sprawdzonych planów.

Archiwa muszą być poza projektami, także wykluczonymi. Bez `--records` powstaną obok planu w `cleanup-records/`. Każda operacja tworzy osobny podkatalog:

- numerowane ZIP-y: manifest i zachowane pliki diagnostyczne;
- `result.json`: ścieżki, wyniki, pominięcia, liczniki i nazwy archiwów.

Najpierw powstają **wszystkie archiwa kandydatów dopuszczonych do wykonania**. Skrypt sprawdza CRC i SHA-256 zachowanych plików, a dopiero potem rozpoczyna usuwanie. Brak miejsca lub błąd archiwizacji zatrzymuje operację przed usuwaniem. Nie usuwa automatycznie niepełnych archiwów ani wcześniejszych zapisów operacji.

## Zakres i zabezpieczenia

- Tylko rozpoznane rodziny bezpośrednich podkatalogów `work/`: `go-cache`, `test-Eastward_*`, `installer-tests-*`, `installer-trial1`, `install …`, `release-test`, `package-test-*`, `package-tests-*`, `rc-smoke-*`, `delta-go-test-*`, `fake-game-rc1` i konkretne historyczne nazwy testów Party Hard. Dokładna lista znajduje się w stałej `RULE` skryptu.
- Kandydat musi być ignorowany przez Git i nie może zawierać plików śledzonych. Ponowna kontrola następuje przed usuwaniem.
- Zmiana listy plików, inode, rozmiaru, czasu modyfikacji lub ctime względem audytu powoduje pominięcie całego kandydata. Audyt nie oblicza hashów wszystkich danych gry.
- Pomijane są punkty montowania, pliki specjalne, wielokrotne dowiązania twarde oraz drzewa zawierające `.git`, `.venv`, `venv` lub `AGENTS.md`. Repozytoria z nazwą kończącą się na `-bak` są odrzucane.
- Symlink jako kandydat lub element ścieżki katalogów jest odrzucany. Symlinki wewnątrz kopii są tylko usuwane; ich cele nie są czytane ani kasowane.
- Kontrola `/proc` wykrywa katalogi robocze i otwarte pliki procesów własnego użytkownika. Niedostępne procesy są odnotowywane i powodują ostrzeżenie, nie pełną blokadę. To **nie gwarantuje braku aktywności** innych użytkowników, mapowań pamięci ani przyszłych zapisów. Nie uruchamiaj jako root ani podczas równoległej pracy.
- Usuwane są wyłącznie wpisy planu, bez ogólnego `rmtree`. Nowe pliki blokują usunięcie katalogu. Mimo kontroli nie jest to transakcja ani ochrona przed złośliwym procesem podmieniającym dane.

ZIP-y wydań, katalogi `package/`, `build/`, tłumaczenia, narzędzia, środowiska, oryginały i backupy **poza zatwierdzonymi kopiami testowymi** nie są czyszczone. Skrypt nie analizuje ani nie raportuje ich rozmiarów. Nie kasuje całego `work/` i nie podejmuje decyzji na podstawie samego wieku danych.

## Co zostaje z kopii testowej?

Archiwizowane są pliki o rozszerzeniach diagnostycznych/tekstowych, obrazy podglądu, skrypty i konfiguracja (listy `KEEP` i `keep()` w skrypcie), m.in. `.log`, `.txt`, `.md`, `.json`, `.csv`, `.png`, `.py`, `.sh`, `.ps1`. Manifest zachowuje metadane wszystkich wpisów oraz cele symlinków.

**To nie jest pełny backup ani możliwość cofnięcia sprzątania.** Pliki gry i raporty o nierozpoznanych rozszerzeniach mogą zostać usunięte bez zachowania treści. Przed akceptacją skopiuj potrzebne nietypowe materiały poza kandydatów i wykonaj nowy audyt. Oryginały lub backupy instalatora wewnątrz zatwierdzonej kopii testowej także należą do tej kopii i zostaną usunięte.

Rozmiary są podawane w MB = 1 000 000 B, według przydzielonych bloków. Archiwa, kompresja systemu plików, współdzielenie bloków i równoległe zapisy mogą zmienić rzeczywisty przyrost wolnego miejsca.

## Przerwanie i testy

Po błędzie lub przerwaniu odczytaj `result.json`. Usuwanie mogło zakończyć się częściowo; po nagłym zabiciu procesu liczniki mogą być nieaktualne. Nie ponawiaj starego planu w ciemno — sprawdź pozostałości i przygotuj nowy. Kod wyjścia: `0` sukces, `2` wykonanie z pominięciami (lub błąd argumentów CLI), `1` błąd/odmowa, `130` przerwanie klawiaturą.

Testy korzystają wyłącznie ze sztucznych repozytoriów w katalogu tymczasowym (`<tmp>/toolbox-tests`), nie z projektów gier:

```sh
python3 -B -m unittest discover -s tests -p test_project_cleanup.py
```
