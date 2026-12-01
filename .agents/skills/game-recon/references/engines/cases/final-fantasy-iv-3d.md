# Final Fantasy IV (3D Remake)

- **Gra / build / platforma:** Final Fantasy IV (3D Remake), Steam PC (AppID `312750`), Windows x86 (`FF4.exe` + Qt5 `FF4_Launcher.exe`); prace offline i testy instalatora pod Linux, runtime gry **NIEPOTWIERDZONE**.
- **Silnik:** własny port C++ (Matrix Software), SDL2 + OpenGL + Windows GDI (`CreateFontIndirectA` + `DrawTextW`).
- **Tekst:** `16 552` wpisy:
  - `11` luźnych plików `EXTRACTED_DATA/files/babil_*.msd` (`MSDA`, UTF-16LE, `2 923` wpisy; `babil_common.msd:0..1` to tabele klawiatury `PL=EN`);
  - `EXTRACTED_DATA/files/MSG_SPECULATION.dat` (`SSAM` → `14` nieskompresowanych `.msd`, `575` wpisów);
  - `EXTRACTED_DATA/files/CAST_EVENT_MSD.dat` (`SSAM` → `351` wpisów `.msd.lz` w Nintendo DS LZ10 `0x10`, `13 047` wpisów — uwaga na powtarzające się kopie tych samych scen w wielu plikach);
  - `menu.txt` (pierwsze `7` linii = slot EN w UTF-8).
  - Poza zakresem: `strings.dat` launchera Qt5 oraz statyczne tekstury PNG w `event2d_pack_Localize.dat`, `TITLE_Localize.dat`, `battle2d.dat`, `MENU.dat`.
- **Eksport / import / walidacja:** `tools/extract_all.py`, `tools/import_all.py` (z własną kompresją LZ10 i weryfikacją roundtrip `MSDA`/`SSAM`/`LZ10` dla każdego pliku) oraz `tools/review_tools.py validate|check|apply|table` (regex `TOKENS` bez `\[[^\[\]]+\]`, bo nawiasy kwadratowe są zwykłym tekstem UI).
- **Fonty i kodowanie:** analiza statyczna `FF4.exe` (`sub_42AC40` / `sub_441FA0`) wykazała, że tekst UTF-16LE z `MSDA` konwertowany jest na UTF-8 (`U+0080..U+07FF` poprawne), a następnie przez `MultiByteToWideChar(CP_UTF8)` trafia do `GetTextExtentPoint32W` / `DrawTextW` na bazie `DEFAULT_GUI_FONT` (`MS Shell Dlg` → `Microsoft Sans Serif` / `Tahoma` w Protonie). Wszystkie 18 znaków PL obsługiwane są natywnie bez `FontPL` i bez patcha EXE (podgląd GDI `16×` w `docs/font_preview.png`); `BABIL_SYMBOL.NFTR` to PNG 384×48 z ikonami `U+E040+`. Potwierdzenie w uruchomionej grze — **NIEPOTWIERDZONE**.
- **Baza terminów:** teksty FF4 Pixel Remaster (`message_assets_all_*.bundle`, slot `en` z polskim przekładem Piopala) użyte jako baza glosariusza (`translation/ff4pr_ref/`), bez podmiany 1:1.
- **Pakowanie i testy:** instalator kopiujący (`copy-installer`, `package/dist/FinalFantasyIV_3D_PL_1.0.0-rc2.zip`, `14` plików, `version_check` na `FF4.exe`, `CAST_EVENT_MSD.dat`, `babil_menu.msd`). Na kopii ze spacjami i polskimi znakami (`Final Fantasy IV — próba`) potwierdzono instalację, reinstalację, obecność nowych tekstów w zainstalowanych plikach, odinstalowanie bez `GameFiles` oraz ostrzeżenie o innej wersji (`n` → kod 2, `T` → kod 0). Testy Windows (`.bat`/`.ps1`) i runtime gry — **NIEPOTWIERDZONE**.
