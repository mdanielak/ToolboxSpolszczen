# Chrono Trigger (Steam, build 2023/07/26)

- **Silnik / platforma**: Cocos2d-x (`libcocos2d.dll`, `Chrono Trigger.exe` PE32 x86, Steam AppID `613830`), Windows (prace offline na Linux).
- **Archiwum (`resources.bin`, `ARC1`)**:
  - 9509 wpisów; szyfrowane LCG-XOR (`seed = 0x19000000 + offset`, `seed = seed * 0x41c64e6d + 0x3039`, `byte ^= seed >> 24`), rekordy spakowane `4B BE uncomp_size + gzip`.
  - Luźne pliki (`cocos2d::FileUtils`) są tylko fallbackiem, gdy wpisu brak w `resources.bin`, więc integracja wymaga przebudowy `resources.bin` (`tools/arc1.py`).
  - Wideo `001.dat`–`008.dat` / `007-en.dat` to MP4 zaciemnione XOR `byte[i] ^= (~i) & 0xff`.
- **Tekst**: `Localize/en/msg/*.txt` (86 plików, 18 645 wierszy UTF-8 / UTF-8-SIG, `CRLF`; 69 z prefiksem `KLUCZ,tekst`, 17 wierszowych). 60 tagów `<...>`, `\` jako łamanie wiersza, `%d`.
- **Fonty (`string_2.bin` → `SQsmall1 Regular`)**:
  - Wspólny TTF dla `en, fr, it, de, es` (wybór w `0x40f810`); wewnątrz `ARC1` zaszyfrowany **Blowfish-CBC** (klucz 8 B `baecb78aea25cae4` powtarzany do 128 bitów w OpenSSL `-provider legacy`, IV = pierwsze 8 B XOR `75fa2995054d415f`, ostatnie 4 B po odszyfrowaniu = rozmiar TTF).
  - `libcocos2d.dll` (`FontFreeType::getGlyphBitmap`) używa `FT_Load_Char(..., 0x8004)` i czyta wyłącznie 8-bit `GRAY` (`ppem ∈ {20, 22, 24, 28, 32, 44}`). Oryginał miał tylko `ó, Ó` i tabelę `EBDT`/`EBLC` (`MONO` 10 ppem).
  - Rozwiązanie: `fontpl napraw` + korekta pikseli na siatce `100` j. (`tools/fix_pixel_font.py` — przywrócenie kropki `Ż`/`ż`, wyrównanie `ć/Ć/Ń/Ś`, `ę`, `ł/Ł`, usunięcie `EBDT`/`EBLC` dla spójnego renderu `GRAY`), re-szyfracja `tools/font_crypt.py`.
- **Pakowanie i testy**: instalator kopiujący `package/copy-installer` (`ChronoTrigger_PL_1.0.0-rc1.zip`, 418 MB). Testy offline (ARC1 roundtrip, `fontpl sprawdz`, FreeType `0x8004`, `instaluj.sh`/`odinstaluj.sh` na kopii z polskimi znakami i `version_check`) **PASS**. Test w uruchomionej grze: **NIEPOTWIERDZONE** (prace offline na Linux).
- **Uwagi**: `sfc_btl.txt`, `sfc_mon.txt`, `sfc_tec.txt` (starsze tabele SNES) i `debug_*.txt` nie były tłumaczone; grafiki `Localize/en/png/*.png` oraz fonty bitmapowe zakończeń zostawiono w EN.
