# gamemaker

Rozpoznanie: data.win lub platformowy odpowiednik, options.ini, audiogroup*.dat. Najpierw szukaj zewnętrznych JSON/CSV. UndertaleModTool jest kandydatem dla wspieranego formatu; zgodność potwierdź na kopii. Strings zawierają również kod, ścieżki i ID. Eksportuj z identyfikatorem i importuj wyłącznie tekst dla gracza. Sprawdź zasoby fontów, zakresy glyphów, atlas i metryki. Nie zakładaj identycznego data.win między buildami.

## Tryb YYC — tekst może być w EXE, nie w data.win (case: Death's Gambit)

GameMaker ma dwa tryby: VM (bytecode w `data.win`) i **YYC (YoYo Compiler, natywny
kod w EXE)**. W YYC tekst dla gracza bywa **wkompilowany w sekcję `.data` pliku EXE**
jako null-terminated C-stringi, adresowane wskaźnikami uint32 (VA) z kodu `.text`
(instrukcje `C7 04 24 <addr>`), a `data.win/STRG` zawiera wtedy głównie kod GML,
nazwy zasobów i shadery. Rozpoznanie YYC: osadzony `FORM` w `.text` EXE, symbole
`gml_Script_*`, duży EXE (setki MB). Dla IT↔EN brak tablicy wariantów — języki to
osobne bloki offsetowe w `.data`; ustalaj je GRANICAMI OFFSETU, nie samą klasyfikacją
słownictwa (krótkie IT/FR/ES mylą się). Import: in-place gdy nie dłuższy; dłuższy →
nowa sekcja PE + aktualizacja wskaźników. Font łaciński bywa pełny (Coldstyle miał
komplet PL) — potwierdzaj dokładnym parserem glyph table (count@desc+44, tablica
@desc+48), bo heurystyka zaniża liczbę glifów. Pełny przypadek: `cases/deaths-gambit.md`.

## Wydania YYC i aktualizacje

W przypadku Death's Gambit Windows EXE zawiera tekst i wskaźniki zależne od
buildu. Delta dobrana po pełnym SHA-256 działa dla potwierdzonego źródła;
odmienny EXE wymaga osobnej integracji i testu. Nie zakładaj zgodności po nazwie
sklepu ani odporności na przyszłe aktualizacje. PowerShell 5.1 wymaga BOM dla
skryptu UTF-8 z polskimi komunikatami. Test instalatora na kopii i poprawny hash
wyniku nie potwierdzają działania ani renderu w uruchomionej grze.

## Scribble: lista glifów z `<Font>.yy` (case: Islets)

Jeśli w logu gry jest „Scribble: Welcome…”, tekst rysuje biblioteka Scribble. Wtedy **lista glifów jest czytana z plików
`<Font>.yy` obok EXE** (Included Files), a nie z rekordu FONT w `data.win`; piksele nadal z atlasu w `data.win`. Dodanie glifów tylko do
FONT+TXTR daje `?` mimo poprawnego atlasu. Łataj oba miejsca i zachowaj CRLF `.yy`. Szybki test: litery obecne w oryginale działają,
dodane dają `?`. Nie zakładaj, że `.yy` w katalogu gry to artefakty dewelopera — sprawdź w logu, czy jest Scribble.

## Eksport tekstu vs żywy plik językowy

Eksportowany plik (np. `translation_*_english.ini`) może być starszy niż żywy wielojęzyczny INI. Porównaj zbiór ID i treść sekcji
docelowej z żywym plikiem, zanim zaczniesz tłumaczyć; ID nieobecne w tłumaczeniu zostaną w grze po angielsku.

## Fonty sprite’owe i dostęp do danych w Windows

W buildzie UFO 50 Steam 23016581 funkcja `font_add_sprite_ext` ignoruje
`yorig`. Wyższy sprite z pełnym tłem może przykryć sąsiednią linię przy stałym
odstępie. Odtwórz ciasny ekran w grze i uwzględnij teksturę, metryki oraz wybór
fontu w kodzie. Przy wyjątkach dla jednej sceny lub podgry sprawdź, czy font
jest globalny, i rozważ odrębny uchwyt zamiast globalnej zmiany metryk.

Gdy runner zgłasza brak poprawnego `data.win`, mimo zgodnej sumy pliku, sprawdź
DACL w docelowym katalogu jako konto uruchamiające grę. Przeniesienie z katalogu
tymczasowego na tym samym woluminie może przenieść jego ograniczone ACL. W tym
przypadku zapis do istniejącego pliku zachował dostęp z dziedziczenia.
Szczegóły: `cases/ufo-50.md`.

## Przypadki (indeks: `cases/INDEX.md`)
- `cases/crypt-custodian.md` — YYC; test kanarka aktywnego INI; fonty bitmapowe przez UMT.
- `cases/islets.md` — VM; wielojęzyczny INI; nowy chunk w data.win → crash, rekord in-place działa; Scribble czyta glify z `.yy`; nieaktualny eksport tekstu.
- `cases/keep-driving.md` — YYC; Lyre 2.2.1 z binarnym NSV.
- `cases/ufo-50.md` — VM; Base64 JSON `ext/ENGLISH/{0..50}_Text.json` + `STRG` `TEXT_META`; sprite-fonty `font_add_sprite_ext` (`sFont*` + `.yytex` `2zoq`).
- `cases/mindcop.md` — VM; izolacja bytecode slotu French (12 136 wystąpień JSONL); 12 bitmapowych `FONT` z kaflami FontPL.
