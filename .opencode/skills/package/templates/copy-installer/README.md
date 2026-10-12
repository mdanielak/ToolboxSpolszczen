# Gotowy instalator kopiujący pliki

Skopiuj ten katalog do projektowego `package/installer/`. Zmień dane w kopii
`config.example.json` (np. `package/config.json`) i uzupełnij CZYTAJ_MNIE.
Nie przepisuj instalatorów dla każdej gry.

```sh
python3 package/installer/build.py --config package/config.json \
  --payload work/integrated --readme package/CZYTAJ_MNIE.txt \
  --output package/dist/NazwaGry_PL_0.1.0-rc1
```

Autor: Python 3.11+. Gracz: Windows PowerShell 5.1 albo Linux/Steam Deck z Bash
4.3+ i narzędziami systemowymi GNU (w tym `sha256sum`, `sync -f`). Bez Pythona,
Go, sieci i instalowania zależności. Wydanie: folder, ZIP, sześć wejść
instaluj/odinstaluj BAT/PS1/SH, CZYTAJ_MNIE i jawnie wymienione `GameFiles/`.
Generator nie nadpisuje istniejącego wydania. Skrypty PS1 mają BOM, BAT CRLF.
Każda próba budowy ma osobny log `<wydanie>-build-*.log` obok folderu i ZIP
(awaryjnie w katalogu tymczasowym). Log obejmuje pliki, tworzenie i kontrolę ZIP
oraz sukces/błąd; jego ścieżka pojawia się na ekranie. Nie trafia do paczki gracza.

## Dane do podstawienia

- `title`, `version`: nazwa i wersja widoczna w logu (nie blokuje nadpisania).
- `slug`: stałe ID spolszczenia, nie zmieniaj między wersjami. Wyznacza folder stanu.
- `app_id`: potwierdzony numer Steam; `000000` to tylko przykład do podmiany.
- `markers`: istniejące znaczniki identyfikujące grę; nie pliki dodawane przez mod.
- `process_names`: rzeczywiste nazwy procesu na docelowych platformach;
  `[]` oznacza brak wykrywania. Sprawdź to na grze, zwłaszcza pod Protonem.
- `files`: wyłącznie gotowe pliki integracji; ścieżki względne ze `/`.
  Generator wbudowuje listę i SHA-256 w obydwa instalatory.

## Obsługa gracza

Jedna wykryta gra → automatyczny wybór, backup, nadpisanie i sprawdzenie.
Bez pytania o zamknięcie gry, wersję czy zgodę na nadpisanie. Numer starszej
wersji i nieznany hash pliku nie blokują **instalacji**. To nie dowodzi zgodności
spolszczenia z dowolnym buildem gry. Wykryty proces blokuje operację; nie jest
zabijany. Kontrola procesu jest pomocnicza, nie gwarantuje zamknięcia gry.

Brak/wiele instalacji → błąd z instrukcją, bez zgadywania:

```text
instaluj.bat -GamePath "D:\Gry\Nazwa gry"
./instaluj.sh --game "/ścieżka/do/gry"
```

Analogicznie `odinstaluj.bat` / `odinstaluj.sh`. Odinstalowanie nie potrzebuje
GameFiles. BAT zostawia okno z wynikiem (`pause` wyłącznie po operacji);
`TOOLBOX_NO_PAUSE=1` wyłącza końcową pauzę w automatycznych testach.
Log od startu przy paczce, awaryjnie w katalogu tymczasowym; etapy i licznik
plików na ekranie i w logu: `Instaluję: resources.pak...`, po kontroli wyniku
`Zainstalowano: resources.pak`, a dla identycznego pliku `Bez zmian`.
Odinstalowanie informuje o przywróceniu/usunięciu każdego pliku.
Zielony sukces / czerwony błąd, gdy terminal pozwala.
SHA sprawdza integralność paczki, kopii i wyniku; nie jest listą dozwolonych
buildów gry. GOG lub inną instalację poza Steam wskaż ręcznie powyższym argumentem.

## Backupy i ograniczenia

Stan jest w `<gra>/.<slug>-pl/`:
- `base.tsv` i `base/`: pierwszy zastany stan; nigdy nie nadpisuj kopii.
  Może zawierać obce spolszczenie — nie nazywaj go wtedy czystym oryginałem.
- `installed.tsv`: hashe zainstalowanych plików, również z poprzednich wersji,
  których nie ma już w nowej liście `files`. Nowa wersja nie usuwa ich automatycznie.
  Odinstalowanie przywraca wszystkie zapisane pozycje.
- `operations/`: zachowane kopie sprzed kolejnych operacji i materiały ratunkowe.
  Zajmują miejsce; brak automatycznego czyszczenia kopii.
- `lock/`: blokada równoległych operacji. Po brutalnym przerwaniu pozostaje,
  wymagając diagnostyki, a nie ślepego ponowienia.

Brak pierwszego pliku zapisuje się jako `-`: odinstalowanie usuwa tylko własny,
niezmieniony plik. Gdy zasób zmieniono po instalacji, odinstalowanie odmawia;
ponowna instalacja nadal może go nadpisać, zachowując snapshot. Snapshot
bieżącej operacji służy także do próby automatycznego cofnięcia błędu. Jeśli
cofnięcie nie powiedzie się, kopie i blokada pozostają. To **nie** odporność
na utratę zasilania ani współbieżne obce modyfikacje.

Dowiązania wewnątrz zasobów/stanu są niedozwolone. Na Linux zasoby muszą być
na systemie plików katalogu gry. Nie migruje automatycznie backupów obcych
instalatorów. Zachowaj ich paczki, jeśli potrzebujesz czystych oryginałów.
Wymagane miejsce: payload + pierwszy backup + pełna kopia sprzed operacji
+ przygotowane wyniki; historyczne snapshoty zwiększają zapotrzebowanie.
Brak miejsca podczas przygotowania przerywa przed podmianami zasobów.

## Próby przed wydaniem

Testy toolboxa: `TMPDIR=/tmp/opencode python3 -B -m unittest discover -s tests`.
Na rozpakowanym ZIP sprawdź też rzeczywistą konfigurację gry: instalacja,
nadpisanie innej wersji/obcych plików, odinstalowanie, dodatkowy/brakujący
payload, dowiązanie, uszkodzony backup, blokada, błąd zapisu i rollback.
Zachowaj pierwsze kopie i porównaj wszystkie przywrócone bajty.
Testy Linux nie potwierdzają Windows, Steam Deck ani działania gry.
PowerShell musi przejść osobne próby w Windows przed deklaracją wsparcia.
