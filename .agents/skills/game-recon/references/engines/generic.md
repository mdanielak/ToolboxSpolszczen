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
- OTF/CFF z 65 535 glifami nie pozwala zwyczajnie dopisać kolejnych. W trzech Noto tego buildu sprawdziło się użycie pustych, niekodowanych i niereferencjonowanych slotów; kontroluj również UVS/layout, słownik CFF i szerokości. Zachowaj dotychczasowe glify/tabele. Historyczne warunki dawnych fontów nie uruchamiają ponownej kontroli licencji w nowym projekcie — obowiązują zasady `font-check`. To nie uniwersalna zgoda na nadpisywanie CID.
- Przy dokładaniu konturów CFF sprawdź kierunek wypełnienia. W Serif bbox „I” obejmował szeryfy: użycie go jako grubości kreski dało za ciężkie „ł”. Poprawkę oceń wizualnie i kontroluj advance/LSB, nie tylko obecność w cmap.
- Widoczna litera może nadal rozcinać słowo: analizuj klasyfikator i shaper dokładnego buildu, niezależnie od pokrycia fontu. W Eastward statycznie wykazano brak 16 PL w klasie łacińskiej; patch PE przeszedł kontrole offline, lecz runtime pozostaje NIEPOTWIERDZONE. Nie przenoś kodu/adresów publicznego forka w ciemno.
- Rozdziel akceptację renderu offline, screenshot użytkownika z konkretnej sceny i test nowej wersji w grze. Nie rozszerzaj jednego dowodu na wszystkie fonty, layout lub wydanie; tekst może być również bitmapą albo występować równocześnie w JSON i packed sceny.

## AGS / TrueType — warunkowe lekcje The Crimson Diamond

Przypadek: [The Crimson Diamond, AGS 3.6.1.25 / Windows v1.10v6](cases/the-crimson-diamond.md). Kontrola na Linux i akceptacja fontów offline; runtime NIEPOTWIERDZONE.

- Przy dopisywaniu konturów TrueType kierunek wypełnienia musi być zgodny z bazą. W tym buildzie przeciwny kierunek kreski ł/Ł wycinał trzon. Test maski bazowej i nowej litery potwierdził brak utraty tuszu po poprawce; samo cmap tego nie dowodzi.
- W bitmapopodobnym TTF oceniaj akcenty również w małej skali i całych słowach. Sprawdzaj advance, LSB, siatkę i kerning źródła: poprawka odstępów może być potrzebna nawet bez zmiany bazowych konturów. Nie stosuj automatycznie jednej komórki odstępu ani tych samych wymiarów akcentu do innych fontów.
- Dłuższy ogonek może przekroczyć descent. Ponownie odczytaj granice zapisanych glifów i metryki; zmienione szerokości/interlinia wymagają osobnej kontroli UI. Zachowaj wersję do porównania i zmieniaj tylko zatwierdzony zakres.
- Testując maski Pillow w mode `1` z ImageChops, używaj wypełnienia 255, nie 1: w tym teście wartość 1 powodowała fałszywe wykrywanie utraty pikseli. Kontroluj także poprawność samego testu obrazu.
- W tym AGS TTF współistnieją z WFN bez PL. Pokrycie TTF i akceptacja podglądu nie potwierdzają użycia właściwego slotu ani priorytetu luźnych fontów. Wymagany jest oddzielny test runtime.
- Natywny eksport TRS może scalać identyczne ciągi; sekcja pierwszego wystąpienia nie wyznacza wszystkich zastosowań. Sprawdzony w tym projekcie roundtrip TRA UTF-8 nie lokalizuje sam słownika parsera i nie zastępuje testu gry.

## LÖVE 11.x w buildzie fused — warunkowe lekcje Arco

Przypadek: [Arco, Steam app 2366970 / Windows x64](cases/arco.md). Nie zakładaj, że każda gra LÖVE jest fused ani że każdy fused ma ZIP od stałego offsetu — ustal stub przez analizę sekcji PE i sprawdź EOCD.

- `arco.exe` = stub PE + archiwum ZIP montowane przez PHYSFS. Naprawa tekstu wymaga przebudowy archiwum; uruchomienie `gra.exe <katalog>` nie podmienia zasobów. Kotwicą poprawności narzędzia jest `rebuild(archiwum, {})` dające bajt w bajt oryginał — sprawdź to przed każdą iteracją.
- EOCD ma dwa liczniki wpisów (offset 8 i 10). Po dodaniu plików zwiększ oba: PHYSFS odrzuca niespójne archiwum bez komunikatu, a gra pokazuje okno LÖVE „NO GAME” i proces ma ~80 MB zamiast pełnego zużycia RAM. Objaw diagnostyczny: `n_disk != n_total`.
- Offsety lokalne w katalogu centralnym są zip-relative; stary wpis kopiuj bajtowo i patchuj tylko CRC/rozmiary/metodę. Znaczniki czasu nowych wpisów kopiuj z istniejącego wpisu.
- Katalog zapisu (`%APPDATA%\<gra>`) jest montowany z wyższym priorytetem niż źródło gry, więc podmiana plików przez zapis jest technicznie możliwa — odrzuć ją, gdy koliduje z zapisami gracza i chmurą; wybierz przebudowę archiwum.
- W LÖVE tekst bywa tłumaczony poza miejscami wywołań: dialogi mogą przechodzić przez jeden helper UI, a tabela językowa i tak jest źródłem prawdy. Mierz pokrycie porównaniem tabel i literałów, nie liczbą wywołań `TS()`.
- Język startowy może pochodzić z zapisu i platformy, nie tylko z `DEFAULT_LOCALE`. Do testu potrzebny jest świeży profil i kopia zapisu, bo „Nowa gra” potrafi nadpisać slot autozapisu.

## Przypadki (indeks: `cases/INDEX.md`)
- `cases/axiom-verge.md` — MonoGame/FNA, XNB SpriteFont, tekst w ZIP w EXE.
- `cases/day-of-the-tentacle-remastered.md` — Double Fine LPAK, ClassicLoc, credits binarne, MXT5.
- `cases/shovel-knight.md` — silnik C++ Yacht Club, PAK + BMFont, błąd ycToUpper.
- `cases/gra-flash-1.md` — Flash AS2 / SWF: FFDec, Ruffle, fonty osadzone.
