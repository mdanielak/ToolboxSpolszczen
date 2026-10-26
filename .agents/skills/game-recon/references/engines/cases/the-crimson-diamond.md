# The Crimson Diamond — AGS i fonty TextVenture

Stan: 2026-10-15; Windows/Steam v1.10v6 (12.08.2026), AppID 1098770; praca na Linux.
AGS 3.6.1.25 potwierdzony odczytem `game28.dta` wydobytego z CLIB w EXE.
Zakres dowodów: kontrola offline, akceptacja wyglądu v3 przez użytkownika; runtime NIEPOTWIERDZONE.

## Tekst i import na kopiach

- AGSUnpacker v011 przez `tools/AGSBridge.cs` wyodrębnił zasoby i natywny `English.trs`; przekład pozostaje w `Polish.trs`.
- Eksport scala identyczne teksty. Sekcja pierwszego wystąpienia nie opisuje wszystkich zastosowań klucza.
- W tym projekcie kompilator AGSUnpacker obcinał Unicode do bajtów. `tools/tra.py` zapisuje natywny TRA UTF-8 z `ext_sopts`: `encoding=UTF-8`, `gameencoding=.1252`.
- `python3 tools/translation.py build` zapisuje `work/integrated/Polish.tra`; nie aktualizuje sam kopii w `work/integrated/game/`. Potrzebne jawne kopiowanie i ponowny odczyt.
- RC1: odczytano i porównano 14769 par UTF-8. Późniejszy TRS ma 14780 par / 24338 kluczy; 11 uzupełnień nie ma jeszcze w TRA/RC1. Audyt pustych kluczy i pełny review nieukończone.
- Pusty przekład może oznaczać token/parser/identyfikator; PL==EN także nie dowodzi braku pracy. Bliskość importu w SCOM jest wskazówką, nie pełnym dowodem użycia.

## Fonty: błędy i sprawdzone rozwiązania offline

- Wydobyte `agsfnt3.ttf`–`agsfnt6.ttf` (TextVenture) nie miały 18 liter PL. WFN 0–2,7–8 mają po 128 pozycji i nie zawierają polskich kodpunktów.
- TTF osadzone w archiwum nie dowodzą użycia na konkretnym ekranie. Luźne kopie przygotowano w projekcie; wczytanie TTF, wybór slotów i zastosowania WFN w grze pozostają NIEPOTWIERDZONE.
- `tools/patch_fonts.py` dodaje 18 PL i znaki `ä â „ – —` wykryte w rzeczywistym przekładzie. Aktualne cztery TTF pokrywają 107 użytych znaków.
- Pierwszy prototyp błędnie kierował małe `ą` do gałęzi akcentu ostrego. Kontrola samego cmap tego nie wykryła; potrzebne testy kształtu, yMin i podgląd.
- Dodana kreska `ł/Ł` miała kierunek konturu przeciwny do oryginału: przy nakładaniu wycinała trzon. Zgodny kierunek wypełnienia i pełna grubość jednej komórki usunęły ubytek.
- Test mono 1024 ppem porównuje bazowy trzon z nową literą: żaden jego piksel nie może zniknąć. W Pillow mode `1` maski do ImageChops rysować bielą 255; wartość 1 dawała fałszywy wynik testu logicznego.
- Ogonki przesunięto w lewo, wydłużono do 1,5 komórki i pogrubiono. Akcenty ostre poszerzono z 0,5 do 0,75 komórki; boki kropek nad `ż/Ż` także 0,5→0,75. To parametry tych czterech krojów, nie uniwersalny wzorzec.
- Ciasne litery, np. w `Nancy`, wynikały także z metryk źródła: fonty 3/4 miały luz 12/6 jednostek przy siatce 128/64. Nie było tabel kern/GPOS.
- Dodano co najmniej jedną komórkę odstępu i zaokrąglono advance do siatki. Usunięto ujemne położenie dwóch cudzysłowów przesunięciem konturów; nie dodawano spacji do przekładu.
- Zachowano źródłowe kształty glifów, z powyższym przesunięciem cudzysłowów. Źródłowej kropki nad `i` nie zmieniono — użytkownik wycofał tę uwagę.
- Dłuższy ogonek wymagał descent `hhea` fontu 3: −128→−192. Pozostałe `hhea` bez zmian; nowe szerokości/interlinia wymagają testu UI, nie wolno obiecywać identycznego układu.
- V3 względem v2: pogrubiono 16 glifów. Testy potwierdziły przyrost tuszu bez utraty starych pikseli, identyczne pozostałe kontury (w tym ł/Ł), wszystkie metryki hmtx oraz hhea.
- Ponownie czytano zapisane pliki, nie obiekty sprzed zapisu. Użytkownik zaakceptował v3 na podglądzie offline; nie potwierdził działania w grze.
- Cztery zaakceptowane TTF skopiowano do obu katalogów integracji, porównano bajtowo i odczytano. RC1 nadal zawiera wcześniejsze fonty.
- Licencja źródła i pochodnych: CC BY-SA 3.0; autor JuliaMinamata i autorzy pochodni zachowani w `package/LICENCJE_FONTOW.txt`, wraz z opisem zmian. DSIG usunięto z modyfikowanych kopii, gdy występował.

## Narzędzia i dowody

- Python 3.12.3; standard library dla TRS/TRA/paczki. FontTools 4.66.1 i Pillow 12.3.0 w zweryfikowanym wspólnym venv; bez instalowania/aktualizacji pakietów.
- `tools/check_font_revision.py`, `work/font-preview-v3/checks.json`, `docs/font-korekta-v3-porownanie.png` i `docs/font-korekta-v3-detale.png` dokumentują testy i render; `docs/FONT.md` opisuje ograniczenia.
- `package/installer/build.py`: jawny payload TRA, TTF 3–6 i acsetup.cfg; atrybucja poza payloadem. `process_names=[]` — brak potwierdzonego wykrywania procesu.
- RC1 przeszło kontrolę ZIP i testy Bash na sztucznych drzewach: instalacja, powtórzenie, backup, odmowy, rollback po błędzie mv i odinstalowanie. Dowody: `docs/PAKOWANIE.md`, `work/package-test-76n8q4ib/tests.log`.

## Granice potwierdzenia

Brak udanego testu gry; wcześniejszy timeout Wine nie był sukcesem ani dowodem niezgodności.
Wczytanie fontów, UTF-8, zawijanie UI/notatek, parser i zapisy NIEPOTWIERDZONE. Windows/PS1/BAT, Proton i rzeczywisty Steam Deck nieprzetestowane.
Komendy parsera RC1 pozostają EN; eksperymentalna kopia `game28.dta` jest oddzielona i nie trafiła do ZIP. Nie przedstawiać RC1 jako pełnego spolszczenia.
