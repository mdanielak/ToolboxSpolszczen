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


## RC8 — wybór fontów i testy na Windows (Steam build 23016581)

- Wariant C używa fontów eksperymentu B (pełny korpus dużych liter z akcentami, wzrost klatek o 2–6 px). W Lords of Diskonia (gra 33) zachowano cztery fonty RC7: Default, Grimstone, GrimstoneNoBG i Tall. Zmiana dotyczy tylko odwołań gry 33 do tych kopii, więc inne gry nadal dostają B.
- W tym buildzie `font_add_sprite_ext` ignoruje `SPRT.yorig`. Przesunięcie bazy klatki w `TPAG` przesuwa tekst. Przy stałym odstępie 8 px nieprzezroczysty obszar następnego wiersza w wariancie B może przykryć dół poprzedniego, co widać w menu gry 33. Samo porównanie obrazków klatek pomija to zachowanie.
- `tools/fonts-solution-c/prepare.py` odczytuje geometrię RC7 i dodaje 210 potrzebnych prostokątów w wolne miejsca wspólnego atlasu `2zoq`. Zasoby o istniejących pikselach współdzielą prostokąty. Skrypt `install-diskonia-fonts.csx` w UndertaleModTool CLI 0.9.2.0 dopisuje `SPRT/TPAG/TGIN` i zmienia inicjalizację uchwytów w GML.
- UMT odrzucał RC7 z napisami skróconymi in-place przy odczycie `STRG`. Wariant C wykorzystuje geometrię RC7 z upakowanym `STRG` z B na wejściu, a 184 napisy biblioteki odtwarza po indeksach podczas zapisu C. Po serializacji uaktualnia rozmiar zewnętrznego atlasu w `TXTR`. Weryfikuj końcowy plik niezależnym odczytem, także łączność gra → uchwyt → sprite → atlas.
- Zmiana treści pakietu względem RC7 to 9 atlasów, `data.win` i jeden klucz w pliku Divers. `tools/build_ext_patched.py` zachowuje klucze i pola limitów z oryginalnego Base64 JSON. Pole powitania ma dwa wiersze po 12 znaków. W praktyce trzeba zostawić margines na zawijanie słów i porównać tekst z konkretnym ekranem.
- Awaria lokalna: przeniesienie plików z chronionego przez sandbox folderu tymczasowego na NTFS zachowało jego ograniczone ACL. SHA-256 pasował, ale Steam kończył start kodem 1, a GameMaker nie odczytywał `data.win` i wyświetlał wybór pliku. Porównanie DACL wykazało problem. Przywrócono dziedziczenie tylko na dziesięciu zmienionych plikach. Ponowny zapis do istniejących plików zachował DACL. Sprawdź ACL oprócz sum i przeprowadź start zwykłym kontem, ponieważ test kopii z innymi ACL może dać inny wynik.
- Paczka kopiująca RC8 zawiera 61 plików. Windows PowerShell 5.1 i Git Bash na kopiach przeszły instalację, reinstalację, obie decyzje o różnicy wersji i odinstalowanie. Potwierdzono sumy 61 oryginałów po przywróceniu oraz start lokalnego wariantu C przez Steam. Render w ciasnych menu i wyświetlenie krótszej kwestii po korekcie są NIEPOTWIERDZONE. Git Bash nie stanowi testu Protona.
