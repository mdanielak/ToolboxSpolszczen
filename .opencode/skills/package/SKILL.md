---
name: package
description: Buduj proste paczki ZIP z gotowego szablonu kopiowania; automatyczne nadpisanie, backupy, log i instalacja Windows/Linux/Steam Deck. Delty tylko w razie potrzeby.
---

# package

Wynik: wersjonowany folder i ZIP, źródła budowy oraz krótki zapis rzeczywistych
sprawdzeń. Wspólne zasady zgód i pracy określa localizer.
Ścieżki poniżej są względem tego skilla.

## 1. Wejście

Przeczytaj `ANALIZA.md`, istniejące `docs/POSTEP.md`, `docs/PAKOWANIE.md`, generator
oraz instrukcję ostatniego wydania. Zachowaj poprawki użytkownika i sprawny układ
projektu. Przy zmianie samego instalatora wykorzystaj **ten sam sprawdzony
payload**, bez ponownego tłumaczenia/importu.

Ustal tytuł, stały slug, wersję, platformy, AppID, znaczniki gry, procesy, pliki
integracji, slot językowy i zakres. Windows pod Protonem nie jest natywnym Linux;
nie mieszaj ich zasobów. Nie dołączaj całej gry, oryginałów, backupów, zapisów ani
fontów bez prawa do dystrybucji. Format delta sam nie rozstrzyga kwestii prawnych.

Załaduj `game-header-pl`: istniejące grafiki zachowaj, brak grafiki nie blokuje
ZIP. Headery zostają w projektowym `package/`, obok materiałów do publikacji,
nie w payloadzie gry.

## 2. Wybierz najprostszą ścieżkę

**Domyślnie kopiowanie:** gotowy `templates/copy-installer/`, nie nowy instalator
pisany od zera. Przeczytaj jego `README.md` oraz krótki
`references/installer-contract.md`. Skopiuj szablony do `package/installer/`,
uzupełnij dane gry w `package/config.json` oraz krótkie CZYTAJ_MNIE z
`templates/CZYTAJ_MNIE.txt`.

```sh
python3 package/installer/build.py --config package/config.json \
  --payload work/integrated --readme package/CZYTAJ_MNIE.txt \
  --output package/dist/TytulGry_PL_WERSJA
```

Generator (Python 3.11+, tylko u autora) zapisuje osobny log każdej próby budowy:
etapy, pliki, kontrola ZIP i sukces albo błąd. Log `<wydanie>-build-*.log` zostaje
obok folderu i ZIP, nie w paczce gracza; awaryjnie w katalogu tymczasowym.
Generator podstawia listę i SHA-256 plików w oba instalatory. To kontrola
integralności paczki, nie lista dozwolonych wersji/hashów gry. Gracz nie potrzebuje
Pythona ani Go. Dostaje `GameFiles/`, `instaluj.bat/.ps1/.sh`,
`odinstaluj.bat/.ps1/.sh`, CZYTAJ_MNIE oraz wymagane oznaczenia licencyjne.
Wszystko w jednym folderze ZIP. Bez dodatkowego frameworka lub osobnego poradnika QA.
Jeśli trzeba dołączyć pliki licencji, dodaj je do **jawnej listy generatora** przed
budową — nie zmieniaj tylko gotowego ZIP.

**Tylko gdy kopiowanie nie wystarcza:** załaduj `references/deltas.md` i odpowiednie
materiały Bloomtown/Eastward. Zachowaj działający generator delt; nie zastępuj go
pełnymi archiwami bez sprawdzenia rozmiaru i praw dystrybucji.

## 3. Obsługa bez zbędnych pytań

Jedna wykryta gra → backup, nadpisanie, kontrola i wynik. Nie pytaj o zamknięcie
gry ani o wersję spolszczenia. Wykryty proces blokuje zapis bez zabijania gry.
Brak/wiele katalogów → konkretny komunikat z argumentem ręcznej ścieżki, nie wybór
na chybił trafił. Pełne pliki nadpisują także nieznany zastany stan, po backupie;
zgodności z dowolnym buildem gry nie obiecuj. Uszkodzona paczka nadal jest błędem.

Etapy i licznik na ekranie i w logu; dla każdego pliku „Instaluję: …”, po kontroli
„Zainstalowano: …” (identyczny plik: „Bez zmian”). Log od początku, na końcu wyraźny zielony sukces albo
czerwony błąd (sam tekst wystarcza bez kolorów), ścieżka logu i prawdziwy kod wyjścia.
Pierwszy backup to **stan zastany**, nie zawsze oryginał. Kolejne operacje zachowują
kopie do cofania. Odinstalowanie nie usuwa obcych późniejszych zmian ani zapisów gry.

## 4. Sprawdź wydawany ZIP

Po uzyskaniu zgody testuj rozpakowany końcowy ZIP na sztucznym/tymczasowym drzewie,
nie na właściwej grze. Wystarczy mały skrypt i log:

- składnia i uruchomienie na dostępnych platformach; kody błędu także przez wrappery;
- instalacja → ponowienie → inna wersja/nieznany plik → odinstalowanie;
- ścieżki ze spacjami i PL, plik dodany przez mod, zmieniona lista plików wydania;
- brak/uszkodzony/dodatkowy payload, dowiązania, uszkodzony backup, blokada;
- błąd podczas podmian i sprawdzone cofnięcie; brak fałszywego sukcesu, log także błędu;
- wykrywanie Steam na kontrolowanych danych: dodatkowa biblioteka, inny installdir,
  zero/jedna/wiele instalacji; bez odczytu/zapisu prawdziwej gry.

Porównaj wszystkie wyniki i pierwsze kopie. Brak PowerShell/Windows oznacza
**niewykonane**, nie „działa”. Linux nie dowodzi Windows, symulacja nie dowodzi
Steam Deck/Flatpak, instalacja plików nie dowodzi działania gry. Nie obiecuj
odporności na utratę zasilania na podstawie próby błędu zapisu.

## 5. Zakończenie

CZYTAJ_MNIE: krótki opis i zakres, prawdziwy status, Windows, Linux/Deck,
odinstalowanie, backupy i istotne ograniczenia. Zachowaj prostotę Beacon Pines /
Crypt Custodian. W `docs/PAKOWANIE.md`: komenda, źródło payloadu, wersja narzędzi,
ZIP/rozmiar, wykonane i niewykonane testy, ograniczenia oraz stan prawdziwej gry.

`docs/POSTEP.md` zapisuj w punktach określonych przez localizer.
Nie zapisuj nieudanej budowy jako wydania ani nie twórz fikcyjnego RC.
