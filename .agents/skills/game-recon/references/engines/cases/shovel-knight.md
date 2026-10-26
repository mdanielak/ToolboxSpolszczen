# Shovel Knight: Treasure Trove — Yacht Club Games Engine (C++ / PAK / BMFont)

Przypadek: [Shovel Knight: Treasure Trove, Steam v4.1a, build 2021-02-06, Windows x86 PE32].
Praktyka i narzędzia przygotowane w ramach projektu spolszczenia.

## 1. Silnik i formaty archiwów (.pak)
- **Silnik:** Autorski silnik C++ Yacht Club Games Engine (`yc*`).
- **Kontenery `.pak`:** Nieskompresowane archiwa binarne z wyrównaniem do 8 bajtów. Nagłówek 24 B: `flags (0)`, `count`, `entry_offsets_table (0x18)`, `name_offsets_table`. Tablica zasobów zawiera nagłówki 32 B z rozmiarem (`uint64`) i funkcją skrótu `ycHash::hashlittle` (Bob Jenkins `lookup3` z ziarnem `initval = 123456789`).
- **Tablica nazw zasobów:** Ciągi znaków ASCII zakończone `0x00` na końcu pliku PAK, wyrównane do 8 bajtów.

## 2. Tabele tekstowe (.stl oraz .stm/.stb)
- **Zasoby `.stl` (`loctext_eng.pak`):** Zawierają `dialogue_eng.stl` (2923 wiersze) oraz `menus_eng.stl` (3162 wiersze). Nagłówek `row_count`, `col_count` (1), po czym tablica offsetów `uint64` do ciągów UTF-8.
- **Krytyczna zasada silnika (`Row 0`):** Wiersz 0 w `dialogue_eng.stl` oraz `menus_eng.stl` musi zawierać wartość `"English"`, ponieważ silnik używa jej jako klucza wyszukiwania kolumny w `dialogue/speakers.stb` i `menus/credits.stb`. Zmiana tej komórki powoduje brak nazw mówców w grze.
- **Zasoby monolityczne `.stb` / `.stm` (`global_free.pak`, `credits_roll.pak`):** Zawierają nagłówek 64 B z tablicą skrótów `hashlittle`, tablicą offsetów oraz kubełkami mieszającymi dla wierszy (`row_count // 3`) i kolumn (`col_count // 3`).
- **Format tagów i makr:** Silnik obsługuje formatowanie tekstu w `ycTextFormatter.cpp`: tagi stylów `<f cn=...>...</f>`, trzęsienie `<s>...</s>`, falowanie `<w>...</w>`, ikony przycisków `<b action=...></b>` oraz zmienne `@a..@z` i `printf`. Makra mówców `[!Speaker]` w przypadkach zależnych należy zastępować odmienioną nazwą w odpowiednim tagu koloru `<f cn=...>`.

## 3. Czcionki runtime (AngelCode BMFont) i błąd silnika ycToUpper
- **Główny font (`pressStart_8.fnt` + `pressStart_8_0.png`):** Posiada w oryginale 18/18 polskich znaków diakrytycznych (`ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ`).
- **Pomocniczy font UI (`04b_03_10.fnt` + `04b_03_10_0.png`):** Posiada w oryginale tylko `ó` i `Ó`. Atlas 256×256 zajmuje glifami tylko pas `y = 0..16`. Rekonstrukcja 16 brakujących znaków w technice pixel-art na `y = 18..24` z zachowaniem linii bazowej (`base=6`, `lineHeight=8`) zapewnia 100% pokrycia PL.
- **Krytyczny błąd silnika w `ycToUpper` (ShovelKnight.exe @ VA 0x0044EABA, raw 0x4DEBA):**
  - Niektóre ekrany gry (np. menu Shovel Knight Showdown) wymuszają wielkie litery za pomocą wewnętrznej funkcji silnika `ycToUpper(codepoint)`.
  - Dla zakresu Unicode `U+0139..U+0148` (w którym leżą litery `Ł`, `ł`, `Ń`, `ń`) kod silnika zamiast odejmować 1 dla parzystych kodów ma błędną operację: `((codepoint - 1) & 1) + 1` (`48 83 e0 01 40 c3`), która zwraca kod `1` dla liter wielkich oraz `2` dla liter małych!
  - Ponieważ fonty nie posiadają glifów `id=1` ani `id=2`, silnik podstawia fallback — znak zapytania `?` (`id=63`).
  - **Dwuwarstwowe rozwiązanie:**
    1. *Warstwa assetów:* W `pressStart_8.fnt` oraz `04b_03_10.fnt` dodajemy aliasy `char id=1` oraz `char id=2` wskazujące na metryki i pozycję atlasu `Ł` (`id=321`).
    2. *Warstwa kodu binarnego:* W instalatorze podmieniamy 6 bajtów pod `0x4deba` na `a8 01 75 01 48 c3` (`test al, 1; jnz ret; dec eax; ret`), co w pełni przywraca poprawną obsługę `Ł/ł/Ń/ń` w całym silniku.

## 4. Instalacja i dystrybucja
- **Metoda:** Samodzielny instalator delta (`installer.py` + `payload.xz` ~194 KB). Instalator tworzy kopie `.bak`, wstrzykuje zmodyfikowane zasoby do plików PAK, aplikuje bezpieczną poprawkę silnika w `ShovelKnight.exe` (z kopią `.bak`) i umożliwia pełne odinstalowanie.
