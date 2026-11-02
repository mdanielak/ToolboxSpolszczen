# Keep Driving — GameMaker YYC (x64), Lyre 2.2.1 (CSV + binarny NSV), fonty pikselowe w data.win

Studio / seria: — (nieustalone w projekcie).
Silnik: GameMaker, LLVM-WINDOWS / YYC 64-bit (`options.ini` `[LLVM-WINDOWS]`), Steam 2756920, build 25583437.
Tekst: moduł JujuAdams **Lyre 2.2.1** — `loc_source.csv`/`.nsv` (EN) i `loc_translations.csv`/`.nsv` (języki).
Fonty: rastrowe w `data.win` (m.in. Fusion Pixel, SIL OFL; tagi `[fnt_dashboard_mid]`, `[fnt_option]`).
Glosariusz: `../../../../glossary/references/keep-driving.md` (z `STYLE_GUIDE.md`).
Źródło: projekt `KeepDriving_PolishTranslation` (`PLAN_SPOLSZCZENIA.md`, `CZCIONKI.md`, `docs/POSTEP.md`), 2026-10.
Stan: 3892/3892 kluczy przetłumaczone, review partii 01–07; instalacja testowa wykonana; fonty i runtime NIEPOTWIERDZONE.

## Tekst
- `loc_source.csv`: `Comments,Key,String,Metadata` (5007 wierszy); `loc_translations.csv` — kolumny
  istniejących języków (fr-fr, de, ru, zh-hans, ja…). 3892 klucze źródłowe do przekładu.
- **Gra czyta binarne `.nsv`**, nie tylko CSV — napisano generator NSV
  (`tools/build_polish_files.py`) i instalator testowy z `--restore`.
- Dane `*.kdr` odwołują się do kluczy `L@…` (np. `L@work_janitor_title`) — kontrola regresji kluczy.
- Zachowuj `\n`, `[c_white]`, `[spr_…]`, `[region,…]` i tagi fontów `[fnt_…]`.
- Mody: `%localappdata%\KeepDriving\mods\` (lokalne nadpisują Workshop, `info.kdr`) — brak dowodu,
  że API modów doda język albo font; nie projektować na tym założeniu bez prototypu.

## Fonty
- Brak luźnych TTF/FNT — fonty w `data.win`; istniejące kolumny mają cyrylicę i CJK, ale to nie dowodzi
  pokrycia PL. Procedura: test `ąćęłńóśźżĄĆĘŁŃÓŚŹŻ` w realnym UI; w razie braków UndertaleModTool
  (wersja zgodna z buildem) na kopii `data.win`. Zmodyfikowany Fusion Pixel nie może nosić tej nazwy (RFN).
- YYC: tekstów w kodzie szukaj jak w `deaths-gambit.md`; tu cały UI idzie przez Lyre.
