# Instalator kopiujący (domyślny dla silników innych niż Unity)

Skopiuj ten katalog do projektowego `package/installer/`, uzupełnij kopię
`config.example.json` (np. `package/config.json`) i CZYTAJ_MNIE z
`../CZYTAJ_MNIE.txt`. Nie przepisuj instalatora dla każdej gry.

```sh
python3 package/installer/build.py --config package/config.json \
  --payload work/integrated --readme package/CZYTAJ_MNIE.txt \
  --output package/dist/NazwaGry_PL_0.1.0-rc1 \
  --originals "/ścieżka/do/czystej/kopii/gry"
```

Autor: Python 3.11+. Gracz: Windows PowerShell 5.1 albo Linux/Steam Deck z bash
i podstawowymi narzędziami (`cp`, `mkdir`, `rm`; `sha256sum` opcjonalnie). Bez
Pythona, sieci i instalowania zależności. Wydanie: folder i ZIP z `GameFiles/`,
`instaluj`/`odinstaluj` w wersjach BAT, PS1 i SH oraz `CZYTAJ_MNIE.txt`.
Generator nie nadpisuje istniejącego wydania; każda budowa ma osobny log obok wydania.

## Konfiguracja

- `title`, `version`: nazwa i wersja widoczne dla gracza.
- `slug`: stałe ID spolszczenia — nie zmieniaj między wersjami (folder kopii `.<slug>-pl`).
- `markers`: pliki/foldery, po których instalator rozpozna folder gry. Muszą być
  charakterystyczne dla tej gry (np. `CassetteBeasts.exe`), nie ogólne (`UnityPlayer.dll`).
- `exclude_markers` (opcjonalne): względne ścieżki do plików lub folderów
  charakterystycznych dla wykluczanych wydań, np. dema. Wystarczy jeden obecny
  znacznik, aby pominąć folder automatycznie i odrzucić jego ręczne wskazanie.
  Użyj znacznika, którego nie ma w obsługiwanej wersji gry.
- `files`: gotowe pliki spolszczenia, ścieżki względne z `/`.
- `keep_existing` (opcjonalne): pliki z `files` z ustawieniami gracza. Instalator kopiuje je
  tylko wtedy, gdy nie ma ich w grze; odinstalowanie usuwa je jak inne dodane pliki.
- `version_check` (opcjonalne, **maks. 3**): kluczowe pliki gry, np. EXE lub główny
  plik danych. Build liczy ich SHA-256 z `--originals` (czysta gra, dla której
  powstało spolszczenie). Przy innej wersji instalator pyta `[t/N]`
  (Enter anuluje), a po instalacji
  pokazuje pomarańczowe ostrzeżenie. Nigdy nie odmawia sam z siebie.
  W Unity wybierz `<Gra>_Data/boot.config` zamiast EXE: `build-guid` zmienia się z każdą
  kompilacją, a EXE często zostaje bez zmian.
- `app_id`, `process_names` ze starych konfiguracji są ignorowane.
- `launch_options` (opcjonalne): jedna linia opcji uruchamiania dla Steama.
  Instalator Bash wyświetla ją po instalacji. Generator BepInEx ustawia ją wg platformy.

## Zachowanie dla gracza

1. Log `instalator-*.log` w folderze instalatora (awaryjnie w katalogu tymczasowym).
2. Szukanie gry: argument (`-GamePath` / `--game`) → folder instalatora (paczka
   rozpakowana w grze) → Steam (z dodatkowymi bibliotekami), GOG, Epic; na Linux
   Steam (też Flatpak), `~/Games/Heroic`, `~/Games`. Jedna gra → automatycznie;
   kilka → wybór numeru; brak → pytanie o ścieżkę (zła ścieżka → ponowne pytanie,
   Enter → anulowanie).
3. Sprawdzenie wersji (jeśli `version_check`): inna wersja → `[t/N]`.
4. Pasek `i/N` w terminalu oraz `[i/N] Instaluję: …` w logu i po przekierowaniu.
   Przed pierwszym nadpisaniem oryginał
   trafia do `<gra>/.<slug>-pl/base/`; pliki, których wcześniej nie było, są
   zapisywane w `.<slug>-pl/added.txt`. Sumy skopiowanych plików podmieniających
   oryginał są w `installed.tsv`: gdy aktualizacja gry nadpisała spolszczenie,
   ponowna instalacja odświeża kopię w `base/` (Linux: wymaga `sha256sum`).
5. Koniec: zielony sukces, pomarańczowe ostrzeżenie (inna wersja gry) albo czerwony
   błąd z podpowiedzią. Kody wyjścia: 0 sukces, 1 błąd, 2 anulowano.
   BAT informuje o konieczności rozpakowania całego ZIP-a, gdy brakuje plików paczki.
   Po wyniku w terminalu instalator czeka na Enter (`TOOLBOX_NO_PAUSE=1` wyłącza pauzę).
6. Odinstalowanie (bez `GameFiles`): przywraca `base/`, usuwa pliki z `added.txt`,
   kasuje `.<slug>-pl`. Plik, który gra podmieniła po instalacji (suma
   spoza `installed.tsv`), zostaje, a gracz dostaje zalecenie sprawdzenia spójności plików.
   Bez `sha256sum` i ze starszym stanem przywracane jest całe `base/`. Działa także ze stanem po starszym
   instalatorze (`base/` + wpisy `-` w `base.tsv`). Instalacja zapisuje w folderze gry
   `odinstaluj-spolszczenie-<slug>.bat` (PS1) lub `.sh` (Bash), a kopię skryptu w `.<slug>-pl/`:
   gracz odinstaluje spolszczenie także po skasowaniu paczki. Ten plik jest w `added.txt`.

Bez blokad i rollbacku: błąd w połowie instalacji zostawia kopie
oryginałów, a `odinstaluj` je przywraca. Gra w `Program Files` może wymagać
uruchomienia instalatora jako administrator.

## Próby przed wydaniem

Testy toolboxa: `python3 -B -m unittest discover -s tests`. Na rozpakowanym ZIP
sprawdź na kopii gry: instalację, ponowną instalację, odinstalowanie i (jeśli jest
`version_check`) ostrzeżenie o innej wersji. Test na kopii nie potwierdza działania
spolszczenia w grze.
