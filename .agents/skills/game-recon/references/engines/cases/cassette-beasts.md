# Cassette Beasts — Godot 3.5.1 PCK + PHashTranslation, font bitmapowy, DLC (zakończone, runtime NIEPOTWIERDZONE)

Studio: Bytten Studio / Raw Fury. Steam AppID 1321440, Windows x64.
Silnik: Godot 3.5.1. Teksty w `*.translation` (RSRC/PHashTranslation, smaz).
DLC „Pier of the Unknown”: osobny `dlc/01_pier.pck` z własnym `metadata.tres`.
Źródło: projekt `Cassette Beasts_PolishTranslation` (2026-11-02), gra nietknięta.

## Tekst i dowody
- 9 tabel głównych PHashTranslation (11 308 wierszy) + `01_pier_release` (308).
- `project.binary` = ECFG; `locale/translations` to PoolStringArray 99 ścieżek;
  `TranslationServer` dociąga `_pl` / `_<locale>` z tej listy. `locale/locale_filter` nieużywane.
- DLC: `res://global/DLC.gdc` (stringi XOR 0xB6) robi `scan_dlc_metadata`,
  `read_metadata`, `TranslationServer.add_translation`, `load_pck`.
  Rejestracja PL = wpis w `dlc/01_pier/metadata.tres` + plik `.pl.translation` w PCK.
- Ekstrakcja/zapis: `tools/godot_translation.py dump|extract|build|verify|audit`;
  CSV `id,text`; klucze EN i hash_table zostają, zmieniają się offsety; locale `pl`.
- Review: `tools/review_tools.py` z adapterem na `translation/{en,pl}` i
  `{dlc_en,dlc_pl}`; walidacja placeholderów/BBCode i identyczności PL==EN.

## PCK i paczka
- PCK v1: „GDPC”, 84 B nagłówka + liczba wpisów, wpisy (pascal-string, u64 offset,
  u64 size, 16 B MD5), dane wyrównane do 16. Builder wstawia 16-bajtowe odstępy
  między wpisami — delta musi je odtworzyć.
- Patch główny: `tools/build_patched_pck.py` podmienia `project.binary`,
  `menus/title/LanguageMenu.tscn` (przycisk `Btn_pl`), font Archaniołów i dodaje
  9 plików `.pl.translation`. Wynik 1 029 929 680 B.
- DLC: `tools/build_patched_dlc_pck.py`; 177 wpisów, 29 706 768 B.
- Delta zamiast 1 GB payloadu: `tools/make_delta.py` (segmenty `o`/`b`, gzip,
  SHA-256 źródła i wyniku) + `package/installer/build.py` (PS1/BAT, backup,
  `File.Replace`, rollback). ZIP 1,8 MB; główna delta 1 523 308 B gz, DLC 19 967 B gz.
- Instalator sprawdzony na kopii gry: instalacja, ponowne uruchomienie,
  deinstalacja, brak DLC, obca wersja pliku, brak payloadu. Gry nie uruchamiano.

## Font
- Archaniołowie: VCR OSD Mono bez ąćęłńóśźż. Przebudowa z własnych konturów
  (`tools/build_archangel_pl_font.py`, 225 glifów, 18/18 PL, advance 1200),
  podmiana samego TTF pod `res://ui/fonts/archangel/archangel.vcr_osd_mono.ttf`,
  bez zmian `.tres`. Wygląd w grze NIEPOTWIERDZONY.

## Pułapki
- Oryginalny `dlc/01_pier.pck` ma wyzerowane pola MD5 — weryfikator musi
  porównać bajty zamiast odrzucać zerowy skrót.
- 16-bajtowe wyrównanie wpisów powoduje „brakujące” bajty przy rekonstrukcji;
  bez segmentów odstępów delta wychodzi krótsza.
- DLC jest opcjonalne: instalator pomija je, gdy pliku nie ma.
- Review: 623 propozycje główne + 32 DLC; decyzje: Gauntlet → „Turniej”,
  New Wirral → „na New Wirral”, Nowhere → „Donikąd”.
- Nie uruchamiać gry ani instalatora w katalogu gry bez zgody; dowody runtime
  oznaczać jako NIEPOTWIERDZONE.
