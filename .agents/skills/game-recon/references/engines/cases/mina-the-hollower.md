# Mina the Hollower — Yacht Club Games C++ (YCD `*.pak.yc`), arkusze `*.stb.yc`, bitmapowe `*.font.yc`

Studio / seria: Yacht Club Games (to samo studio co Shovel Knight, inny świat). Silnik: autorski C++ YC (nowszy format niż PAK/STL z SK).
Tekst: arkusze STB w YCD. Fonty: bitmapowe `*.font.yc` (atlas 8 bpp), oryginał ma polskie znaki. Glosariusz: `../../../../glossary/references/mina-the-hollower.md`.
Źródło: projekt `Mina the Hollower_PolishTranslation`, 2026-11-22. Stan: wydanie 0.9-rc1 (instalator kopiujący), runtime NIEPOTWIERDZONE.

## Gra i platforma
- Steam AppID 1875580, build 24161969, natywny Linux x64 (`MinaTheHollower`); dane `data/*.pak.yc` wspólne nazwami z Windows (cmap Win/Nix/Osx w jednym data/). Windows niesprawdzony.

## Tekst
- `data/global.pak.yc` → `menus/dialogue.stb.yc` (1266), `menus/speakers.stb.yc` (215); `data/global_startup.pak.yc` → `menus/menus.stb.yc` (2502). Kolumny językowe English/French/Russian…, brak slotu PL.
- Metoda: polski tekst w kolumnie `English` (gracz zostawia język angielski). Klucz `arkusz|wiersz`.
- Składnia: `<f cn=kolor>…</f>`, `<s>`, `<w>`, `<au …>`, `<rnd>`, ikony `<b action=…>`/`<b anim=…>` (`</b>` opcjonalne → w walidatorze 'b' jako void + `</b>` token), makra `[!Mówca]` (rozwijane do wpisu speakers `<f cn=…>Nazwa</f>`), zmienne `[@pay]`, printf `%i %s %02d %llu %.2f` (bez flagi spacji: „25% less” to tekst). Gra używa `\n`; `\r` to wada.
- `[!Player]` → imię profilu („REGISTER YOUR NAME”): zostawić makro w mianowniku. Pozostałe makra mówców w przypadku zależnym zastępować odmienioną nazwą w tym samym tagu (`<f cn=thorne>Thorne'a</f>`); walidator porównuje sygnatury po rozwinięciu makr z arkusza speakers.

## Eksport / import (sprawdzone)
- `tools/yc_lib.py` + `tools/mina_lib.py` (`extract(game_dir)`, `import_texts(game_dir, data, out_dir)`) — czysty Python, bez binarek gry. Import liczy dryf (wiersz w grze ≠ EN wzorca) i zapisuje tylko 2 paki.
- Roundtrip: import na kopię → `extract` z kopii → 0 rozbieżności z PL (3973 wpisów z PL; 10 pustych EN).
- Przekład trzymany jako `translation/pl/pl.json` ({klucz: PL}); `tools/new_tl.py` (next/put/validate/build) — partie z walidacją makr/tagów przy zapisie; `build` → `translations_compiled.json` (pole `pl`) dla importu.

## Fonty
- `global_startup.pak.yc` → `fonts/Gothic7px-Bold`, `Gothic8px-Bold`, `Gothic8px-Regular`: tablica glifów od 0x128, rekord 32 B `<5i3f` (kod, x, y, w, h, advance, xoff, yoff), górna krawędź = baza − yoff, margines 2 px; za tablicą atlas 8 bpp (0/255); nagłówek: W 0x104, H 0x108, rozmiar atlasu 0x118, rozmiar pliku 0x38/0x40.
- Wszystkie kroje mają 18/18 liter PL i „ ” … – —. FontPL-v2 i font-check dały poprawne, ale użytkownik wybrał oryginał (wygląda lepiej). Narzędzie: `tools/ycfont.py` (info/tottf/fromttf/render), bezstratna konwersja atlas↔TTF.

## Pakowanie
- Instalator kopiujący toolboxa: files = 2 paki (~56 MB, ZIP ~9 MB); markers `data/global_startup.pak.yc`, `data/catbutler.pak.yc`, `data/flyby_hollowersGuild.pak.yc`; version_check = oba paki.
- Testy na kopii (ścieżka ze spacją i PL znakami): instalacja, reinstalacja, inna wersja n/T, odinstalowanie — OK. Windows/Deck/runtime — niewykonane.

## Pułapki
- Wcześniejsze cudze wersje (v4/v5, model Flash): doklejone końcówki do makr („[!Thorne]a”), angielskie nazwy w menu przy polskich w dialogu, `\r\n` w tabliczkach, puste wpisy = EN w grze. Sprawdzać grep-em całego korpusu.
- Walidator: `%` w zwykłym tekście i `<b>` bez `</b>` dają fałszywe alarmy bez dopasowania adaptera.
- Tekst poza arkuszami (EXE, inne PAK, `credits`, `passerby`, `replaceWordsCheat`) — niesprawdzony / pominięty.
