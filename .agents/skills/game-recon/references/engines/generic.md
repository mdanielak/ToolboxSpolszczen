# generic

## Telltale Tool T3 — warunkowa lekcja Batman: The Enemy Within

Przypadek Windows/Steam build 4499028: [Batman: The Enemy Within](cases/batman-the-enemy-within.md).
Przed ekstrakcją zinwentaryzuj wszystkie kopie zasobów w bazie, aktualizacjach odcinków, patchach P3/P4 i Noir.
Poprawny eksport bazowych tabel i hash instalacji nie dowodzą użycia tych plików przez grę.
Nowsze tabele mogą zmieniać ID i metadane: importuj na własnym oryginale danej wersji,
a przekład odzyskuj po zgodnym EN i kontekście. Nie wnioskuj o aktywnym języku z samego wystąpienia jego nazwy w prefs.
Warunki i potwierdzenia runtime są opisane w przypadku; nie przenoś nazw archiwów ani profilu narzędzi na inne gry.

Szukaj istniejących en/pl CSV, JSON, XML, YAML, PO i katalogów locale. Najpierw użyj istniejącego mechanizmu językowego. Binarny strings to wskazówka, nie kompletna metoda ekstrakcji ani stabilny identyfikator. Ustal encoding, sposób ładowania i bezpieczny import. Dla własnego formatu przygotuj mały skrypt i zachowaj kopię EN. Nie twierdź, że gra używa silnika na podstawie pojedynczej DLL.

## MOAI/Lua i fonty — warunkowe lekcje Eastward

Przypadek: [Eastward, Steam build 13400350 / Windows x64](cases/eastward.md), prace offline na Linux. Nie traktuj formatu `.g`, PGF ani adresów EXE jako wspólnych dla wszystkich gier MOAI.

- Mapuj font od sceny/stylesheet przez indeks zasobów do rzeczywistego atlasu lub OTF. W Eastward atlas Pixel Operator i cztery kroje menu w ttf.g wymagały osobnych poprawek; obecność TTF lub poprawne ó nie dowodzi pokrycia PL.
- Przy rozszerzaniu atlasu zachowaj stare piksele, współrzędne i metryki, sprawdź wolne miejsce oraz parę deskryptor–tekstura. Zweryfikuj ponowny odczyt po imporcie i pełną interpunkcję, nie tylko 18 liter PL; Comicoro w tym projekcie odrzucono przez braki ASCII.
- OTF/CFF z 65 535 glifami nie pozwala zwyczajnie dopisać kolejnych. W trzech Noto tego buildu sprawdziło się użycie pustych, niekodowanych i niereferencjonowanych slotów; kontroluj również UVS/layout, słownik CFF i szerokości. Zachowaj dotychczasowe glify/tabele. Historyczne warunki dawnych fontów nie uruchamiają ponownej kontroli licencji w nowym projekcie — obowiązują zasady `fontpl-v2`. To nie uniwersalna zgoda na nadpisywanie CID.
- Przy dokładaniu konturów CFF sprawdź kierunek wypełnienia. W Serif bbox „I” obejmował szeryfy: użycie go jako grubości kreski dało za ciężkie „ł”. Poprawkę oceń wizualnie i kontroluj advance/LSB, nie tylko obecność w cmap.
- Widoczna litera może nadal rozcinać słowo: analizuj klasyfikator i shaper dokładnego buildu, niezależnie od pokrycia fontu. W Eastward statycznie wykazano brak 16 PL w klasie łacińskiej; patch PE przeszedł kontrole offline, lecz runtime pozostaje NIEPOTWIERDZONE. Nie przenoś kodu/adresów publicznego forka w ciemno.
- Rozdziel akceptację renderu offline, screenshot użytkownika z konkretnej sceny i test nowej wersji w grze. Nie rozszerzaj jednego dowodu na wszystkie fonty, layout lub wydanie; tekst może być również bitmapą albo występować równocześnie w JSON i packed sceny.

## AGS / TrueType — warunkowe lekcje The Crimson Diamond i The Excavation of Hob's Barrow

Przypadki:
- [The Crimson Diamond, AGS 3.6.1.25 / Windows v1.10v6](cases/the-crimson-diamond.md). Kontrola na Linux i akceptacja fontów offline; runtime NIEPOTWIERDZONE.
- [The Excavation of Hob's Barrow, AGS 3.6.1.35 / Linux x64 i Windows](cases/the-excavation-of-hobs-barrow.md). UTF-8, układ UI, fonty i wykrywanie instalacji; runtime wcześniejszych RC potwierdzony, RC10 sprawdzony statycznie.

- **Błąd ConvertUtf8ToAscii na Linuksie / Steam Decku (`setlocale .1252`):** W AGS 3.6.1 na Linuksie silnik próbuje `setlocale(LC_CTYPE, ".1252")`, co zwraca `NULL`. Przy `options[49] == 1252` (`OPT_GAMETEXTENCODING`) ten build traci klucze tłumaczenia. Rozwiązanie: przestawienie `options[49] = 0` w luźnym `game28.dta` (nadpisującym zasób z CLIB) – silnik pomija konwersję do ANSI i bezpośrednio renderuje UTF-8.
- **Narracja / Maszyna do pisania (np. `Typer.asc`):** Wypisywanie znak po znaku przez `String.Substring` może omijać translację `GetTranslation()`. Wstrzyknięcie wywołania `GetTranslation` + `CREATESTR` w bajtkodzie skryptu przywraca tłumaczenie narracji.
- **Wtyczka `agsspritefont`:** Wtyczka może nadpisywać sloty fontów TTF bitmapowym jednobajtowym sprite'em bez polskich znaków. Przekierowanie wywołań wtyczki w bajtkodzie skryptu na nieużywany slot przywraca natywny silnik FreeType z pełną obsługą znaków PL w TTF.
- **Struktura bloków `.tra` (`ReadTraBlock`):** W tym buildzie wymagana kolejność/ID bloków to `2=GameID`, `1=Dict`, `3=TextOpts`, `0="ext_sopts"` (16-bajtowa nazwa + 64-bitowy rozmiar `<q`); zamiana `1` i `2` lub dopisanie `ext_sopts` do bloku `3` kończy się błędem `Game ID does not match`.
- **Bitmapowy `AGSFNT2.WFN` i kontrola szerokości GUI (`320x180`):** W tym projekcie podpowiedzi hotspotów (`gOverHotspot`) używają bitmapowego `AGSFNT2.WFN` z obrysem — wymagało to obniżenia oryginalnego małego `z`/`s` z 5 px do 4 px oraz zostawienia 1 px przerwy pod akcentem (`ć, ń, ó, ś, ź, ż`). Dla kontrolek GUI warto weryfikować szerokość pikselową z `hmtx` (`200` jedn. = `1 px` w `Munro 10pt`, `125` jedn. = `1 px` w `8pt`), bo przy sztywnych polach (`gHelp`, `gAutosave`, `gSettings`) polski tekst potrafi wyjść poza ekran lub nachodzić na suwaki i sąsiednie wiersze.
- Przy dopisywaniu konturów TrueType kierunek wypełnienia musi być zgodny z bazą. W tym buildzie przeciwny kierunek kreski ł/Ł wycinał trzon. Test maski bazowej i nowej litery potwierdził brak utraty tuszu po poprawce; samo cmap tego nie dowodzi.
- W bitmapopodobnym TTF oceniaj akcenty również w małej skali i całych słowach. Sprawdzaj advance, LSB, siatkę i kerning źródła: poprawka odstępów może być potrzebna nawet bez zmiany bazowych konturów. Nie stosuj automatycznie jednej komórki odstępu ani tych samych wymiarów akcentu do innych fontów.
- Dłuższy ogonek może przekroczyć descent. Ponownie odczytaj granice zapisanych glifów i metryki; zmienione szerokości/interlinia wymagają osobnej kontroli UI. Zachowaj wersję do porównania i zmieniaj tylko zatwierdzony zakres.
- Testując maski Pillow w mode `1` z ImageChops, używaj wypełnienia 255, nie 1: w tym teście wartość 1 powodowała fałszywe wykrywanie utraty pikseli. Kontroluj także poprawność samego testu obrazu.
- W tym AGS TTF współistnieją z WFN bez PL. Pokrycie TTF i akceptacja podglądu nie potwierdzają użycia właściwego slotu ani priorytetu luźnych fontów. Wymagany jest oddzielny test runtime.
- Natywny eksport TRS może scalać identyczne ciągi; sekcja pierwszego wystąpienia nie wyznacza wszystkich zastosowań. Sprawdzony w tym projekcie roundtrip TRA UTF-8 nie lokalizuje sam słownika parsera i nie zastępuje testu gry.
- Mierz dokładnie tekst renderowany po tłumaczeniu. Przy niestandardowym menu używaj tej samej szerokości w renderze, obliczaniu wysokości i obszarze wyboru. W AGS `GetTextHeight` ma historyczną różnicę jednego piksela. Jednowierszowe listy sprawdzaj w pikselach w ich docelowej czcionce.
- Testuj wczytanie starszego zapisu. AGS może odtworzyć pozycję i tekst kontrolki po zmianie jej danych w `game28.dta`. Sam test nowej gry nie sprawdza tego przypadku.
- Porównuj też raster wielkich i małych liter w rzeczywistych rozmiarach. W tym projekcie kompletne mapowanie znaków w TTF i WFN maskowało identyczne kształty części liter. WFN wymaga osobnego sprawdzenia położenia dolnej krawędzi glifu.
- W instalatorze używaj znacznika charakterystycznego dla tytułu. `audio.vox` i `speech.vox` występują w innych grach AGS. Windows może mieć CLIB w EXE, a Linux oddzielny plik `.ags`.


## LÖVE 11.x w buildzie fused — warunkowe lekcje Arco

Przypadek: [Arco, Steam app 2366970 / Windows x64](cases/arco.md). Nie zakładaj, że każda gra LÖVE jest fused ani że każdy fused ma ZIP od stałego offsetu — ustal stub przez analizę sekcji PE i sprawdź EOCD.

- `arco.exe` = stub PE + archiwum ZIP montowane przez PHYSFS. Naprawa tekstu wymaga przebudowy archiwum; uruchomienie `gra.exe <katalog>` nie podmienia zasobów. Kotwicą poprawności narzędzia jest `rebuild(archiwum, {})` dające bajt w bajt oryginał — sprawdź to przed każdą iteracją.
- EOCD ma dwa liczniki wpisów (offset 8 i 10). Po dodaniu plików zwiększ oba: PHYSFS odrzuca niespójne archiwum bez komunikatu, a gra pokazuje okno LÖVE „NO GAME” i proces ma ~80 MB zamiast pełnego zużycia RAM. Objaw diagnostyczny: `n_disk != n_total`.
- Offsety lokalne w katalogu centralnym są zip-relative; stary wpis kopiuj bajtowo i patchuj tylko CRC/rozmiary/metodę. Znaczniki czasu nowych wpisów kopiuj z istniejącego wpisu.
- Katalog zapisu (`%APPDATA%\<gra>`) jest montowany z wyższym priorytetem niż źródło gry, więc podmiana plików przez zapis jest technicznie możliwa — odrzuć ją, gdy koliduje z zapisami gracza i chmurą; wybierz przebudowę archiwum.
- W LÖVE tekst bywa tłumaczony poza miejscami wywołań: dialogi mogą przechodzić przez jeden helper UI, a tabela językowa i tak jest źródłem prawdy. Mierz pokrycie porównaniem tabel i literałów, nie liczbą wywołań `TS()`.
- Język startowy może pochodzić z zapisu i platformy, nie tylko z `DEFAULT_LOCALE`. Do testu potrzebny jest świeży profil i kopia zapisu, bo „Nowa gra” potrafi nadpisać slot autozapisu.

## EDuke32 / Build — warunkowe lekcje Ion Fury

Przypadek: [Ion Fury, Steam / natywny Linux](cases/ion-fury.md). Dotyczy gier EDuke32 z GRP (ZIP) i CON/DEF; inne porty Build (BuildGDX, Raze) mogą ładować zasoby inaczej.
- Luźne pliki w katalogu gry nadpisują `*.grp` — paczka bez modyfikacji grp. Tekst: komendy CON + `localization` w DEF wybierane przez `locale` w `autoexec.cfg`.
- Nie tłumacz `definegamefuncname` (klucze `*.cfg` bindowań); etykiety dawaj przez `localization`.
- Fonty to kafle ART: nowe glify jako `tilefromtexture` (PNG + yoffset) + `chr` w `tilefont`; skanuj tekst pod kątem znaków bez `chr` (np. „–”).

## OGRE / CEGUI — warunkowa lekcja TROUBLESHOOTER: Abandoned Children

Przypadek: [TROUBLESHOOTER: Abandoned Children, Steam build 25474262 / Windows x64 przez Proton](cases/troubleshooter-abandoned-children.md). Prace offline i testy paczek na Linux; runtime w grze **NIEPOTWIERDZONE**.

- **Banery wyglądające na grafikę (`NOW PLAYING...`, `MISSION COMPLETE`, `DATA UPLOAD`):** zanim zaczniesz szukać tekstur, sprawdź `CEGUI/datafiles/layouts/*.layout` i skrypty `.lua` — stylizowane napisy mogą być tekstem renderowanym osobnym fontem wektorowym (tu `HemiHead` w `hemiheadbdit.ttf`, który miał już komplet 18 znaków PL).
- **Zlokalizowane obrazy (`LocaleImage.xml`):** gdy angielski napis na ekranie samouczka nachodzi na ramki lub oznaczenia `[1]`/`[2]`, czyste fragmenty tła można pobrać z odpowiednika w innym języku (tu wersji koreańskiej `kor`), gdzie tekst źródłowy był krótszy.

## Własny silnik GRA2 / LuaJIT — warunkowe lekcje Legend of Grimrock 2

- W [Steam Windows x86 build 588981](cases/legend-of-grimrock-2.md) ta sama stała LuaJIT może identyfikować globalną tabelę, pole tabeli lub porównanie tekstowe i jednocześnie wyświetlać etykietę. Sprawdź użycia stałej w bytecode (`GGET`/`GSET`, `ISEQ`, `TGETS`/`TSETS`) i rozdziel klucz od wyświetlanego tekstu.
- Dynamiczne tokeny przekazywane do `string.capitalize` w runtime można zlokalizować przez wstrzyknięcie małego helpera do `util.lua` (dopisanie nowych stałych na początek tablicy GC zachowuje ujemne indeksy `~operand` wszystkich istniejących instrukcji).
- Przy mapie jednobajtowej sprawdzaj ładowanie glifów powyżej 127 w każdej ścieżce renderowania. W tym buildzie atlas wymagał korekty rozszerzania indeksów ze znakiem, podczas gdy ścieżka TrueType miała osobną pętlę odczytu. Potwierdź oba renderery w grze.

## Przypadki (indeks: `cases/INDEX.md`)
- `cases/axiom-verge.md` — MonoGame/FNA, XNB SpriteFont, tekst w ZIP w EXE.
- `cases/day-of-the-tentacle-remastered.md` — Double Fine LPAK, ClassicLoc, credits binarne, MXT5.
- `cases/shovel-knight.md` — silnik C++ Yacht Club, PAK + BMFont, błąd ycToUpper.
- `cases/coromon.md` — Solar2D (Corona SDK), Lua 5.1 w resource.car, fonty Kroeger 18/18 PL.
- `cases/mina-the-hollower.md` — silnik C++ Yacht Club (nowszy): YCD `*.pak.yc`, arkusze STB, `.font.yc`, makra mówców z odmianą.
- `cases/ion-fury.md` — EDuke32/Build: CON + DEF localization, fonty ART tilefont.
- `cases/gra-flash-1.md` — Flash AS2 / SWF: FFDec, Ruffle, fonty osadzone.
- `cases/metroid-dread.md` — Mercury Engine / SwitchRecomp: format BTXT, atlas fontu MTXT/DXT5 z NxSwizzle, LayeredFS mod.
- `cases/the-temple-of-elemental-evil.md` — Troika Engine + TemplePlus: MES/DLG w CP1250, VFS loose files, bitmapowe fonty TIG (.fnt/.fntart).
- `cases/troubleshooter-abandoned-children.md` — własny klient OGRE/CEGUI/Lua: słowniki .dic w zaszyfrowanym Package, CFF z 65 535 glifami, selektor języka w Lua.
- `cases/chrono-trigger.md` — Cocos2d-x (`ARC1` LCG-XOR + gzip); tekst `Localize/en/msg/*.txt`; szyfrowany TTF `string_2.bin` (Blowfish-CBC, bez `EBDT`/`EBLC`).
- `cases/wildermyth.md` — Java / libGDX (`wildermyth.jar`): natywne `.properties` `_pl`, dynamiczny `RuntimeSkin` (`incremental=true` + `PixmapPacker` 2048) z TTF uzupełnionych przez `FontPL`.
- `cases/final-fantasy-iii-3d.md` — własny port C++ (SDL2 + Windows GDI): luźne `files/*.msd` (`MSDA`), patch `FF3_Win32.exe` omijający `libiconv` dla UTF-8, natywna obsługa PL przez `DrawTextW(DEFAULT_GUI_FONT)`.
- `cases/final-fantasy-iv-3d.md` — własny port C++ (SDL2 + Windows GDI): `babil_*.msd` (`MSDA` UTF-16LE), `SSAM` (`CAST_EVENT_MSD.dat` LZ10, `MSG_SPECULATION.dat`), natywna obsługa PL przez `MultiByteToWideChar(CP_UTF8)` + `DrawTextW` bez patcha EXE.
