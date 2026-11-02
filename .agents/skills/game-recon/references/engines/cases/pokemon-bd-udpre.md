# Pokémon Brilliant Diamond (uDPRE + Luminescent Platinum) — Unity 2019.4 / IL2CPP z narzędziami projektu, TMP SDF + dynamiczny fallback

Studio / seria: ILCA / The Pokémon Company (oryginał Switch); port PC: projekt społeczności uDPR/uDPRE; mod Luminescent Platinum.
Silnik: Unity 2019.4.27f1, IL2CPP, Windows x64 — gra przebudowana z własnego zrzutu Switch (romfs v1.3.0).
Tekst: MSBT (128 arkuszy, 56 014 stringów, 2,06 mln znaków) — eksport/import przez CLI `uDPRE.exe json export/import text`.
Fonty: TMP SDF statyczny `efigs_font` + łańcuch fallbacków do dynamicznego TMP z osadzonego OTF (CFF CID-keyed).
Glosariusz: `../../../../glossary/references/pokemon-bd-udpre.md` (+ osobny glosariusz nazw ruchów w projekcie).
Źródło: projekt `I:\gry_\Pokemon-UDPR-decomp-pl\Spolszczenie` (`README.md`, `ANALIZA.md`, `docs/FONT.md`, `PAKOWANIE.md`), 2026-11-01 … 02.
Stan: wydanie 0.9.3-rc3 (instalator + paczka moda uDPRE); 87,9% objętości tekstu; polskie znaki w grze potwierdzone (wcześniejszy font).

## Dlaczego ciekawy
- To nie „zwykła” gra Unity: dane powstają z konwersji zrzutu, a **projekt dostarcza własne CLI**
  (`export`, `json export/import text`, `convert --edits on`, `mods`). Korzystaj z narzędzi gry/moda,
  zanim napiszesz własny parser assetów — tu import tekstu i konwersja są oficjalną ścieżką.
- Gra nie ma slotu PL → PL w slocie `english` (nieprzetłumaczone zostaje po angielsku, gracz wybiera „English”).
- ID tekstu = nazwa arkusza + etykieta; `tools/build_import.py` waliduje znaczniki MSBT.
- Nazwy Pokémonów, przedmiotów, zdolności, trenerów i miejsc zostają EN (decyzja użytkownika);
  nazwy ruchów przetłumaczone (828/828) z przełącznikiem PL/EN.

## Fonty
- Zasób runtime to bundle UnityFS `StreamingAssets/AssetAssistant/Dpr/font/efigs_font`, nie OTF obok gry.
  Łańcuch: `efigs_font` (statyczny SDF 1024², tylko ł ó Ł Ó) → `or_font` → `efigs_font_fb` (dynamiczny,
  pusty) → `Font` z osadzonym OTF (CFF CID-keyed, Adobe-Japan1-4, 15 444 glify).
- Poprawka: 14 glifów PL dopisane do **OTF** (CFF, cmap, hmtx, vmtx; ogonki z krzywych Béziera,
  advance jak litery bazowe, kerning GPOS odziedziczony), podmieniony tylko obiekt `Font` w bundlu;
  statyczny atlas bez zmian — nowe znaki generuje dynamiczny fallback. Osobne bundle PC i Switch.
- Podgląd Pillow/FreeType ≠ render TMP/SDF; potwierdzenie tylko zrzutem z gry.

## Pakowanie — dwie drogi
- Instalator kopiujący (generator toolboxa): 3 pliki (`Message/english`, `Message/common_msbt`, `efigs_font`).
- **Paczka moda uDPRE** (`udpre_mod.json` format 2, `requires: luminescent`, `conflicts` z innymi
  językami, warstwa opcji `ruchy: pl/en`). Pułapka: warstwa `{"romfs": DIR}` liczy ścieżki od
  `romfs/Data` — dodatkowy folder `Data` daje błąd „A mod brings Switch files uDPRE cannot use on PC”.
