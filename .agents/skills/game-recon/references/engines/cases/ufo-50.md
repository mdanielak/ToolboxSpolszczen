# UFO 50 — GameMaker VM (x64), Base64 JSON + STRG, sprite-fonty `sFont*` + `.yytex` (`2zoq`)

Studio / seria: Mossmouth (Derek Yu, Jon Perry, Eirik Suhrke, Ojiro Fumoto, Paul Hubans, Tyriq Plummer).
Silnik: GameMaker Studio 2 VM (`data.win` IFF `FORM` 54,8 MB, `ufo50.exe` Win64 ~7,9 MB), Steam AppID `1147860`.
Tekst: 51 plików `ext/ENGLISH/{0..50}_Text.json` (Base64 → luźny UTF-8 JSON z trailing commas i kluczami limitów `*_lim`/`*_wl`/`*_wc`, łącznie 8 980 kluczy) + 184 opisy/historie biblioteki w `data.win/STRG` (`TEXT_META`).
Fonty: chunk `FONT` w `data.win` pusty (`0` rekordów); `27` wywołań `font_add_sprite_ext` na spritach `sFont*` (`SPRT`/`TPAG`) + mapach `STRG[16423]`/`STRG[16427]`; piksele w `textures/*.yytex` (`2zoq` = BZip2 + wczesny strumień QOI `fioq`).
Stan: **wydanie `1.0.0-rc1` (9,9 MB ZIP, instalator kopiujący)**, testy offline na kopii ✔, **działanie i wygląd w grze potwierdzone przez użytkownika ✔**.

## Architektura wielogrowa (50 gier + system)
- Ekstrakcja i tłumaczenie rozdzielone na 51 osobnych folderów roboczych `translation/games/{00..50}/` (`en.json`, `pl.json`, `limits.json`, `glossary.md`) + wspólny `translation/glossary.md`.
- Wspólny adapter `tools/review_tools.py` mapuje klucze `<NN>:<klucz>` na całą kolekcję i wspiera walidację per gra oraz globalnie.
- Uwaga na `PRINTF` w `review_tools.py`: jeśli gra nie używa printf (a ma np. `75% AS MUCH`), domyślny regex `PRINTF` łapie `% A` jako format float — wyłącz `PRINTF` w adapterze przed tłumaczeniem/review.

## Fonty sprite'owe i `.yytex` (`2zoq`)
- W `data.win` zachowano dokładnie niezmienione rozmiary wszystkich 34 chunków (`54 792 908 B`):
  - W `STRG[16423]` i `STRG[16427]` podmieniono 1-do-1 2-bajtowe znaki UTF-8 (`ÀÃÄÅÆÒÕÖ` → `ĄĆĘŁŃŚŹŻ`, `àáâãäåæè` → `ąćęłńśźż`), nie dotykając `Ó/ó`, znaków menu języków (`Ç Ñ Ê`) ani napisów końcowych (`Á Â È É Ì Í Î Ï Ô`).
  - Nowe glify (`333` klatki w `20` aktywnych spritach `sFont*`, w tym poprawione smukłe `l`/`ł` i nie-spłaszczone wersaliki) umieszczono w wolnych prostokątach (`pad=2 px`) istniejących 9 atlasów `.yytex` i przepisano wskaźniki `TPAG` oraz `TXTR[tid].textureDataLength` — `9 678` nietkniętych klatek `TPAG` zachowano bit-w-bit.
- Przy aktualizacji `data.win/STRG` (`meta_pl.json`, 184 wpisy biblioteki) podmiana in-place wymaga `len(pl_bytes) <= max_bytes` (pamiętając o 2-bajtowych znakach PL w UTF-8).

## Pakowanie i testy
- Instalator kopiujący (`package/installer/build.py`) spakował `data.win`, `9× .yytex` i `51× ext/ENGLISH/*_Text.json` (61 plików) do `UFO50_PL_1.0.0-rc1.zip`.
- Test offline na kopii gry ze spacjami i polskimi znakami (`instaluj.sh`, ponowna instalacja, `odinstaluj.sh` bez `GameFiles`, ostrzeżenie o innej wersji `n`/`T`) — PASS. Działanie w uruchomionej grze niepotwierdzone.
