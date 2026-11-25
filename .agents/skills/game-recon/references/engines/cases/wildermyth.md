# Wildermyth (adaptacja Nexus + FontPL + copy-installer)

- **Gra / build / platforma:** Wildermyth `1.16+562 Patch` (Steam, natywny Linux x64 / Windows).
- **Silnik:** Java + libGDX (`wildermyth.jar`, `jre/`).
- **Tekst i lokalizacja:** Pliki `.properties` (UTF-8) w `assets/text/` i `mods/builtIn/*/assets/text/`, `.json` w `assets/data/generation/` oraz 15 grafik `*_pl.png` w `assets/ui/`. Gra natywnie obsługuje sufiks `_pl` obok `_de`/`_ru` — adaptacja 2319 plików z `Wildermyth-spolszczenie-1.1-nexus` wykazała 100% pokrycie kluczy `interface.properties` (2262/2262) oraz wszystkich niepustych plików `.properties` w bazie i wbudowanych kampaniach.
- **Fonty i sposób ładowania:** Brak statycznych plików `.fnt`. `RuntimeSkin` w `wildermyth.jar` ładuje surowe pliki `.ttf`/`.otf` z `assets/fonts/` (wg `assets/ui/skin/skin.json`) z flagą `incremental = true` (`FreeTypeFontIncrementalHelper` + `PixmapPacker` `2048x2048`, `kerning = true`), budując atlas glifów dynamicznie w RAM.
- **Sprawdzone braki i naprawa (`FontPL`):**
  - 25 fontów łacińskich (`Alegreya*`, `AlegreyaSans*`, `GloriaHallelujah`, `RobotoCondensed*`) miało już komplet `18/18` PL.
  - 6 fontów miało braki: `KOMTXT__.ttf`, `KOMTXTI_.ttf`, `KOMTXTB_.ttf`, `KOMTXTBI.ttf` (brak 14 znaków), `Neucha-Regular.ttf` (brak 16 znaków), `zodiac-square.ttf` (brak 6 wielkich znaków `ĆŃÓŚŹŻ`).
  - Zamiast podmiany `KOMTXT*` na `Alegreya*` w `skin.json`, brakujące glify dorobiono w oryginalnych `.ttf` narzędziem `FontPL` (`fontpl napraw ... --blizniaki ... --podglad`), uzyskując `18/18` PL i dziedziczenie kerningu (np. `KOMTXT*`: `37` → `58` par `kern`).
  - Rasteryzację i kerning potwierdzono bezpośrednio przez `lib/gdx-freetype-1.11.0.jar` na `jre/bin/java`.
- **Pakowanie:** `copy-installer` (`Wildermyth_PL_1.1.0-rc1.zip`, 2325 plików: 2319 `_pl` + 6 `.ttf`), `markers: ["wildermyth.jar", "assets", "mods"]`, `version_check: ["wildermyth.jar", "version.txt"]`. Testy `instaluj.sh`/`odinstaluj.sh` na kopii gry ze spacjami i polskimi znakami w ścieżce przeszły (instalacja, ponowna instalacja, przywrócenie kopii, ostrzeżenie o innej wersji).
- **Ograniczenia:** Instalator Windows (`instaluj.bat`), GOG/Epic oraz uruchomienie pełnej gry z nowym payloadem pozostają **NIEPOTWIERDZONE** (test offline w `libgdx-freetype` ✔).
