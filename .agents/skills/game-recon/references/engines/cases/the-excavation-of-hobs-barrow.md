# The Excavation of Hob's Barrow — AGS 3.6.1.35, UTF-8 na Linuksie, Typer i SpriteFont

Stan: 2026-11-18; Linux/Steam (build 3.6.1.35 64-bit ELF `ags64`, CLIB v30).
Gra: The Excavation of Hob's Barrow (Cloak and Dagger Games / Wadjet Eye Games).
Zakres dowodów: test runtime w grze ✔ (napisy, menu, narracja maszyny do pisania, 18/18 polskich znaków; po pierwszej rundzie screenów z gry poprawiono dodatkowo `AGSFNT2.WFN`, `gHelp`, `gSettings`, `gAutosave`/`gGameSaved` — poprawki zweryfikowane offline audytem szerokości `hmtx` wszystkich 78 GUI i `font_preview.png`, ponowny test w grze po tej rundzie NIEPOTWIERDZONY), instalator kopiujący przetestowany na kopii.

## Silnik i architektura tekstu

- Silnik: Adventure Game Studio (AGS) 3.6.1.35, pliki danych spakowane w CLIB v30 (`audio.vox`, `speech.vox`, dane gry w zasobach).
- Ekstrakcja tekstu: bezpośredni odczyt bloków `scom` (skompilowany bajtkod skryptów) oraz `game28.dta`.
  Wyodrębniono 7 179 unikalnych tekstów do 10 plików JSON.
- Format translacji: binarny plik `Polish.tra` czytany przez silnik AGS (`WriteTraData` / `ReadTraBlock`):
  - Sygnatura `AGSTranslation\x00` (15 B),
  - **Blok `2` (`kTraFblk_GameID`)**: `int32` ID=2, `int32` rozmiar, `int32` `GameUID` + zaszyfrowany `"Avis Durgan"` `GameName + "\x00"`,
  - **Blok `1` (`kTraFblk_Dict`)**: `int32` ID=1, `int32` rozmiar, pary zaszyfrowanych ciągów zakończone parą pustych zaszyfrowanych ciągów (`"\x00"`),
  - **Blok `3` (`kTraFblk_TextOpts`)**: `int32` ID=3, `int32` rozmiar=12, trzy `int32` (`-1, -1, -1`),
  - **Blok `0` (`"ext_sopts"`)**: `int32` ID=0, **16-bajtowy** ciąg `"ext_sopts\x00..."`, **64-bitowy (`int64` `<q`)** rozmiar bloku oraz `StrUtil::WriteStringMap` (`encoding=UTF-8`),
  - **EOF**: `int32` `-1` (`0xffffffff`).
  - *Uwaga:* Pomylenie numerów bloków `1` (`Dict`) i `2` (`GameID`) lub dopisanie `ext_sopts` wewnątrz bloku `3` zamiast jako 64-bitowego bloku rozszerzonego `0` skutkuje błędem `Game ID does not match` i odrzuceniem pliku `.tra` przez silnik.
- Aktywacja w AGS: plik `acsetup.cfg` w katalogu gry musi zawierać wpis `[language]` oraz `translation=Polish`.

## Kluczowe pułapki techniczne i sprawdzone rozwiązania

1. **Błąd `ConvertUtf8ToAscii` na Linuksie / Steam Decku (`setlocale .1252`):**
   - *Problem:* W AGS 3.6.1 na Linuksie funkcja silnika próbuje ustawić `setlocale(LC_CTYPE, ".1252")`, co w systemach Linux / glibc zwraca `NULL`. Przy włączonym `options[49] == 1` (`OPT_AUTOPARSETXT`) powoduje to błąd krytyczny i wyłączenie gry lub zniekształcenie tekstu UTF-8.
   - *Rozwiązanie:* W luźnym pliku `game28.dta` (nadpisującym zasób z CLIB) bajt `options[49]` jest przestawiony na `0`. Silnik pomija konwersję do ANSI i bezpośrednio renderuje UTF-8.

2. **Maszyna do pisania w narracji (`Typer.asc`) omijająca translację:**
   - *Problem:* W skrypcie `Typer.asc` funkcja `CommentNARRATOR$2` pobierała ciąg znaków i wypisywała go znak po znaku za pomocą `String.Substring`, nie wywołując `GetTranslation()`. W efekcie narracja pozostawała po angielsku mimo załadowanego `Polish.tra`.
   - *Rozwiązanie:* W bajtkodzie skryptu `scom5` wstrzyknięto wywołanie `GetTranslation` + `CREATESTR` przed przekazaniem tekstu do pętli wycinającej znaki. Narracja stała się w pełni przetłumaczona.

3. **Nadpisywanie fontów przez wtyczkę `agsspritefont`:**
   - *Problem:* Wtyczka AGS `agsspritefont` zastępowała fonty dialogowe 9, 13, 14 pojedynczą bitmapą 1-bajtową sprite 15334, która nie posiadała polskich znaków.
   - *Rozwiązanie:* W skompilowanym skrypcie `scom0` przekierowano 56 wywołań wtyczki na nieużywany slot 12. Dzięki temu silnik używa natywnego renderera FreeType z podmienionymi wektorowymi fontami TTF (`agsfnt9.ttf`, `agsfnt13.ttf`, `agsfnt14.ttf`).

## Fonty i układ GUI (`320x180`)

- Gra posiada 15 slotów fontów (14 TrueType `agsfnt0.ttf`–`agsfnt14.ttf` oraz 1 font bitmapowy `AGSFNT2.WFN`).
- Oryginalne fonty TTF nie posiadały polskich znaków diakrytycznych.
- Za pomocą FontTools dodano komplet 18/18 polskich znaków (wraz z dopasowanymi metrykami `hmtx`, `OS/2`, `hhea` i akcentami w stylu pikselowym / retro) oraz polską interpunkcję (cudzysłowy „ ”, pauzy).
- **`AGSFNT2.WFN` (`gOverHotspot` w `scom3`):** Uzupełniono o kody `0..380`. W oryginale małe `z` i `s` miały wysokość wielkich liter (5 px, wiersze `0..4`), co przy 8-kierunkowym obrysie na podpowiedziach hotspotów pod Spacją wyglądało jak `2` (np. `Drzwi`). Obniżono małe `z`/`s` do 4 px (`1..4`) oraz dodano 1 px czystej przerwy w wierszu `1` pod akcentami/kropkami (`ć, ń, ó, ś, ź, ż`), aby nie zlewały się z korpusem litery.
- **Kontrola szerokości pikselowej GUI:** W `agsfnt9.ttf` (`Munro`, `upem=2048`, `SizePt=10`) `200` jedn. `hmtx` = `1 px`, a w `agsfnt5/6.ttf` (`upem=1000`, `SizePt=8`) `125` jedn. = `1 px`. Po testach w grze skrócono 15 zbyt długich etykiet GUI (`gHelp`, `gGameSaved`/`gAutosave`, listy/dzienniki) oraz dodano w `tools/ags_tra.py` funkcję `patch_gui_layout` przesuwającą/poszerzającą kontrolki w `game28.dta` (`gSettings` etykiety głośności, `gHelp`, `gPage3`, `gBoxNote`), eliminując zawijanie i wystawanie tekstu poza ekran `320x180`.

## Dystrybucja

- Spolszczenie wydane w formie bezinstalatorowej nakładki kopiującej (`package/installer/build.py`).
- Zawiera instalatory dla Windows (`.bat`, `.ps1`) oraz Linuksa / Steam Decka (`.sh`), wykonujące kopię zapasową i umożliwiające pełne odinstalowanie.
