# Coromon — Solar2D (Corona SDK), Lua 5.1 w resource.car, fonty bitmapowe Kroeger 18/18 PL, instalator kopiujący

Studio: TRAGsoft. Steam AppID 1218210, Windows x86 (32-bit), wersja 1.5.4 (build 22587572).
Silnik: Solar2D (`2026.3729.e`), runtime `CoronaLabs.Corona.Native.dll`, `lua.dll` (Lua 5.1).
Tekst: 170 modułów `classes.language.*_en-us.lu` wewnątrz `Resources/resource.car` (9021 unikalnych kluczy).
Fonty: bitmapowy krój `Kroeger` w atlasach PNG (plain + outline, rozmiary 10, 10 bold, 8). 18/18 polskich znaków.
Glosariusz: `../../../../glossary/references/coromon.md`.
Źródło: projekt `Coromon_PolishTranslation`, wydanie 1.0.0-rc2, 2026-11-08.
Stan: **spolszczenie ukończone w 100% (9021/9021 kluczy, 2 rundy review, 103 poprawki nałożone), gra ✔**.

## Tekst i kontener zasobów
- Gra przechowuje wszystkie skompilowane skrypty Lua i teksty w archiwum Corona Archive (`Resources/resource.car`, ~238 MB, nagłówek `rac\x01`).
- Każdy moduł językowy to chunk Lua 5.1 zwracający słownik `KLUCZ = WARTOŚĆ` za pomocą instrukcji `LOADK` oraz `SETTABLE`.
- Opracowano strumieniowy repacker `tools/car_archive.py` bazujący na specyfikacji formatu CAR, który przebudowuje archiwum 238 MB w ~2 sekundy z zachowaniem 100% zgodności binarnej (byte-for-byte exact round-trip).
- Iniekcja: podmiana tabeli stałych w bytecode Lua 5.1 (`tools/inject_text.py`) bez konieczności rekompilacji całego kodu źródłowego.
- Klucze lokalizacyjne w formacie `modul:klucz` eliminują kolizje krótkich identyfikatorów (`yes`, `no`, `f1`).
- Review Rundy 2: uzupełniono komunikaty sklepu stylów, warianty zredukowanego RNG, komunikaty błędów sieciowych oraz wprowadzono spójną neutralność płciową w dzienniku zadań.

## Fonty — Kroeger (Kroeger_10, Kroeger_10_bold, Kroeger_8)
- Stan wyjściowy: tylko 6/18 znaków (`ć`, `Ć`, `ł`, `Ł`, `ó`, `Ó`).
- Uzupełniono brakujące 12 znaków w atlasach PNG (`plain_*` oraz `outline_*`) z zachowaniem skali logicznej 4.0:
  * Kreska akcentowa: 2-pikselowy skos w prawo wzorowany na `ć` i `ó`.
  * Kropka: wycentrowany blok logiczny wzorowany na `i`.
  * Ogonek: łuk schodzący 2 piksele logiczne poniżej linii bazowej (zgodny z descenderami `p`, `g`, `y`).
  * Kontur (`outline`): dylatacja 8-sąsiedzka z czarnym obramowaniem w trybie `LA`.
- W module `fonts.glyphIdByCharacter_pixelArt.lu` rozszerzono tablicę znaków o nowe identyfikatory glifów.

## Pakowanie i dystrybucja
- Standardowy instalator kopiujący (`templates/copy-installer`): `Resources/resource.car` oraz 6 plików `Resources/fonts/*.png`.
- Sprawdzanie wersji: SHA-256 pliku `coromon.exe`.
- Samodzielny rollback i automatyczna kopia zapasowa w `.<slug>-pl/base/`.
- Grafiki promocyjne: kwadratowy header PL z flagą obok logo (`package/Coromon_header_PL.jpeg`).
