# Death's Gambit: Afterlife — GameMaker YYC, tekst w .data EXE (C-stringi)

Build: `deathsgambit397.exe`, Steam AppID 356650. Praca offline na Linux natywnym.
Tłumaczenie z WŁOSKIEGO na PL (metoda A użytkownika; UI/nazwy sprawdzone z EN).
Runtime w grze NIEPOTWIERDZONY (brak uruchomienia). Integracja i cykl instalatora
sprawdzone sumą SHA-256 na kopiach.

## Silnik (dowody)
GameMaker Studio 2 w trybie **YYC (YoYo Compiler)** — natywny PE32, nie bytecode.
Dowody: `data.win` (FORM/IFF, chunki GEN8 major=2, STRG, TXTR, FONT, TPAG, SPRT...);
osadzony `FORM` w sekcji `.text` EXE; symbole YYC `ML_LanguageCodes`,
`ML_LocalisedStrings`, `Language_Manager`, `gml_Script_lang_is_latin`, `spr_lang_font`;
`GMLive/gmlive-server.n` (NekoVM, narzędzie dev). NIE Unity → pakowanie: delta.

## Gdzie jest tekst (nietypowe, inaczej niż Axiom Verge!)
Tekst gracza NIE w `data.win/STRG` (tam kod GML `#line gml_Script_...`, nazwy zasobów,
shadery — z 49814 stringów ~3 to tekst gracza). Jest w **`deathsgambit397.exe`,
sekcja `.data`** (raw_off=217118720, rva=0xcf11000) jako **null-terminated C-stringi
UTF-8**, adresowane wskaźnikami `uint32` (VA) z kodu YYC w `.text` (instrukcje
`C7 04 24 <addr>` = mov [esp],addr). PE32, ImageBase=0x400000.
- BRAK tablicy ML wariantów — każdy string ładowany osobną instrukcją. Warianty
  językowe NIE leżą obok siebie; parowanie IT↔EN po pozycji/kotwicach ZAWODNE
  (korpusy przeplecione) — dlatego tłumaczono z włoskiego, nie z parowania.
- Języki w `.data` to osobne, w większości ZWARTE bloki offsetowe, ale przeplecione
  na granicach. Włoski blok: ~217361688–217732156 (potem credits/nazwiska, dalej
  rosyjski, francuski, hiszpański, portugalski). Klasyfikacja per-string po
  słownictwie zawodzi na krótkich/granicznych — pewniejsze są GRANICE OFFSETU bloku.
- Pułapka: pierwszy korpus (klasyfikator językowy) pokrył tylko ~34% bloku IT
  (odrzucił krótkie UI/menu/opcje). Trzeba wziąć WSZYSTKIE teksty z offsetów bloku,
  nie tylko „dość włoskie". Wykluczać twardo cyrylicę/ñ/¿ oraz tokeny GMLive
  (Runtime error, :function, self/call/const...). Finalny korpus IT: 4770.
- Etykieta języka: jeden string `English:Français:Italiano:Deutsch:Español:...`
  (@220103280, poza blokiem IT) — podmiana `Italiano`->`Polski` in-place (krótsze).

## Sprawdzona metoda import (narzędzia stdlib Python, autorskie)
- `exestrings.py` (parser PE: sekcje, null-terminated stringi .data),
  `exeimport.py build_section`: in-place gdy PL≤IT (+zerowanie reszty); gdy PL dłuższy
  → **NOWA SEKCJA PE** `.plpl` na końcu pliku (nagłówek 40B, Characteristics
  0xC0000040 R/W, NumberOfSections++, SizeOfImage=align(rva+vsize)) + aktualizacja
  WSZYSTKICH wskaźników uint32 do starego VA. verify: ponowny odczyt + SHA.
- Dla tego buildu: in-place 2529, relokacja 2240 do .plpl (262144B, użyto ~129KB).
  Jamy zer w .data (łącznie ~23KB) były ZA MAŁE — stąd nowa sekcja.
- Offset to identyfikator dla TEGO buildu, nie stabilny między wersjami.

## Font — WAŻNE (nie zgaduj z pierwszego parsera)
Font łaciński gry = **Coldstyle** (`ft_coldstyle_*` w data.win/FONT, 320 glifów)
ma KOMPLET polskich znaków (ĄĆĘŁŃÓŚŹŻ ąćęłńóśźż) + cały Latin Ext-A. Poprawka
NIEPOTRZEBNA. `ft_ru_*` to Noto Serif tylko ASCII+cyrylica (rosyjski). Parser glifów
GM2: glyph_count@desc+44 (u16), tablica wskaźników@desc+48, glif: u16 char,x,y,w,h.
Pierwszy heurystyczny parser zaniżył liczbę glifów — potwierdzaj dokładnym układem.

## Pakowanie — delta + helper C
Silnik ≠ Unity → delta. Zmiana orig↔PL to ~157KB (wskaźniki+in-place) + 262KB nowa
sekcja; delta ~463KB vs pełny EXE gzip ~50.8MB. Helper własny w C (`dgpatch.c`,
SHA-256 wbudowany, apply/verify/restore, atomowy rename, backup stanu zastanego),
skompilowany statycznie gcc `-O2 -static` → ELF bez zależności (gracz bez Pythona).
Format `.dgpatch`: magic+src_sha+dst_sha+dst_size+rekordy COPY(off,len,bajty).
`instaluj.sh`: wykrywa grę, `pgrep -x` (NIE -f, bo ścieżki z „deathsgambit397.exe"
dają fałszywy alarm), backup, log, --odinstaluj. ZIP 479KB.

## Nieudane próby / pułapki
- Parowanie IT↔EN (pozycyjne, kotwice LIS, difflib) — wszystkie zawiodły: korpusy
  przeplecione, brak tablic indeksujących. Wniosek: tłumacz z włoskiego.
- Klasyfikator językowy na krótkich stringach myli IT/FR/ES (wspólne à/è/la/un).
  Twarde wykluczenia (ñ¿¡/cyrylica/tureckie ş ğ ı) + granice offsetu bloku.
- Błąd nagłówka sekcji PE: 3×uint32+2×uint16 dało 44B zamiast 40B (reloc/linenum
  to 2×uint32 + 2×uint16, nie 3×uint32). Asercja len==40 złapała przed zapisem.
- PUŁAPKA TESTÓW: test instalatora z `--game` wskazującym PRAWDZIWY katalog gry
  nadpisał oryginalny EXE. Zawsze testuj na kopii w temp; przywróć z backupu
  (SHA potwierdza oryginał). Oryginał: SHA 5ef15512...cc37.

## NIEWYKONANE / ograniczenia
Windows helper.exe (dołączono źródło+BUDOWA-WINDOWS.txt; brak MinGW/MSVC u autora),
instaluj.bat niedołączony, Deck/Flatpak nietestowane, działanie w grze NIEPOTWIERDZONE.
Narzędzia: Python 3.12.3 (stdlib; Pillow 12.3.0 tylko do headera), gcc static.

## Lekcje przekrojowe (ogólne, na przyszłość)
- Przy YYC/EXE najpierw ustal GDZIE jest tekst, zanim zaczniesz: duży EXE (setki MB)
  + ubogie STRG = tekst prawdopodobnie w `.data` EXE. Policz stringi „ze spacją/
  interpunkcją" w STRG vs .data — to szybki rozstrzygacz.
- Pokrycie korpusu waliduj niezależnie: policz WSZYSTKIE teksty gracza w bloku i
  porównaj z liczbą przetłumaczonych. Tu pierwszy korpus miał 34% i luka (całe menu)
  ujawniła się dopiero przy review z EN. Nie ufaj samej liczbie „przetłumaczonych".
- Weryfikacja parsera binarnego: błędny heurystyczny parser glifów dał FAŁSZYWY
  wniosek „brak PL w foncie" → omal nie zrobiono zbędnej, ryzykownej poprawki atlasu.
  Zawsze potwierdzaj dokładnym układem struktury, nie heurystyką.
- Integracja na KOPIACH to nie tylko zasada — egzekwuj ją w testach instalatora:
  parametr `--game` w teście musi wskazywać katalog tymczasowy, nigdy prawdziwą grę.
- Delta vs pełny plik: policz realną różnicę (tu 157KB zmian + 262KB sekcja = delta
  463KB vs pełny EXE gzip 50.8MB). Mała zmiana w wielkim pliku → delta zdecydowanie.
- Gdy gracz nie ma Pythona/Go, a jest gcc: samodzielny helper w C + `-static` to
  pewna, przenośna droga (SHA-256 w ~40 liniach). Windows: dołącz źródło + instrukcję,
  nie udawaj przetestowanej binarki.
- git: wyklucz z repo odtwarzalne artefakty (skompilowany helper, .dgpatch, ZIP),
  ale ZACHOWAJ finalne źródło tłumaczenia (translation/*.tsv) — `*.tsv` w .gitignore
  wymaga wyjątku `!translation/*.tsv`.

## Aktualizacja RC2 — Windows (2026-10-31)

+- Obecny korpus ma 4770 wierszy, w tym etykietę języka poza blokiem IT.
+- Przegląd ręczny objął 300 wierszy; walidacja całego TSV wykryła trzy
+  brakujące sekwencje końca wiersza. Nałożono 11 poprawek; pozostały korpus
+  nie ma pełnego przeglądu językowego ani pewnych par EN dla całego tekstu.
+- Z oryginalnego PE32 Steam (SHA-256 5ef15512...cc37) zbudowano RC2:
+  2528 napisów in-place i 2242 relokowane do .plpl; verify OK=4770/0.
+- Delta jest wybierana po pełnym SHA-256 źródła; identyczny EXE z dowolnego
+  sklepu przejdzie, nieznany build jest odrzucany. Inny build wymaga osobnej
+  integracji i testów; sama nazwa sklepu ani numer wersji nie dowodzą zgodności.
+- Windows PowerShell 5.1 wymaga BOM w skrypcie UTF-8 z polskimi komunikatami;
+  bez BOM wystąpiły błędy parsera. File.Replace ze ścieżką kopii podmiany
+  przeszedł test, wariant z $null zawiódł w użytym środowisku.
+- Rozpakowany ZIP RC2 przetestowano na pełnej kopii EXE pod Windows PowerShell
+  5.1, również w ścieżce ze spacją i ą: install, repeat i uninstall z poprawnymi
+  hashami. Na małym przykładzie nieznany EXE i uszkodzona delta zostały odrzucone.
+- Na prośbę użytkownika RC2 zainstalowano w rzeczywistym katalogu; hash wyniku
+  zgodny z integracją, kopia źródła zachowana. Uruchomienia gry i renderu
+  polskich znaków nadal NIE POTWIERDZONO. Linux RC2 nie został zbudowany.
