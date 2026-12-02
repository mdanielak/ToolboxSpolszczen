# Legend of Grimrock 2 — GRA2 / LuaJIT x86, CP1250, bitmapy i TrueType

**Studio / seria:** Almost Human / seria Legend of Grimrock (cz. 2)  
**Silnik:** własny, Steam Windows x86 2.2.4, build 588981, AppID 251730  
**Tekst:** literały LuaJIT, napisy końcowe i tekstury DDS w `grimrock2.dat`  
**Fonty:** mapy jednobajtowe, atlasy zmiennej szerokości i Palatino TrueType  
**Glosariusz:** [Legend of Grimrock 2](../../../../glossary/references/legend-of-grimrock-2.md)  
**Źródło:** Grimrock2_PolishTranslation, RC 1.0.0-rc1, 2026-12-01  
**Stan:** wydanie testowe; wybrane ekrany potwierdzone w uruchomionych kopiach builda 588981.

## Ekstrakcja i import

- GRA2 ma katalog wpisów z 32-bitowym haszem i 64-bitowymi offsetem oraz długością. Import zachowuje kolejność i przelicza offsety. Porównanie 445 skryptów bez podmian przeszło bajt w bajt.
- `python tools/grimrock.py export work/raw` rozbiera literały LuaJIT według zasobu, prototypu i pozycji stałej. Osobno obsługuje format napisów końcowych. Korpus końcowy to 2011 par EN/PL, pięć tekstur i brak błędów walidatora.
- `python -B -X utf8 tools/font_patch.py`, następnie `tools/graphics.py` i `tools/gui_graphics.py` przygotowują zasoby. Grafiki wymagają ImageMagick z DDS. Zachowano oryginalne wymiary, format i poziomy mipmap. Przejrzano obie mapy, testament, atlas UI i ekran ładowania.
- `python tools/grimrock.py build work/rc1-payload/grimrock2.dat --graphics work/graphics/payload` tworzy osobny plik. Do paczki trafia także EXE z `work/fonts/payload`. Odczyt ZIP potwierdził 4822 zasoby i dziewięć ostatnich zmian.
- Przed kwalifikacją literału sprawdź, czy kod używa go jako klucza. Tłumaczenie globalnego `Instructions` wywołało awarię menu. Import chroni stałe użyte przez GGET/GSET. W przypadku wspólnej stałej `Race` pozostawia klucz i przekierowuje wyświetlany tekst KSTR do osobnej stałej. Poprawkę sprawdzono przy ponownym wejściu w instrukcje i w kreatorze.

## Fonty

- TTF miały kontury polskich liter. Ścieżki ładowania nadal wymagały mapowania CP1250 i rozszerzenia atlasów. Przygotowano 13 zasobów, w tym dziewięć atlasów oraz warianty zaznaczenia i poświaty.
- W pierwszym teście po dodaniu glifów menu nadal gubiło znaki. Pięć odczytów indeksów mapy atlasu rozszerzało bajt ze znakiem. Po użyciu rozszerzenia bez znaku i zachowaniu długości instrukcji polskie bajty wskazywały właściwe glify. Korekta dotyczy sprawdzonego EXE Windows x86.
- Test w uruchomionej kopii w 1920×1080 wyświetlił wszystkie 18 znaków w menu bitmapowym i stopce PalatinoTinyScaled TrueType. Podgląd atlasu był osobnym testem. Narzędzia fontów: Pillow 12.3.0, FreeType 2.14.3, FontTools 4.65.0.

## Wydanie i granice testów

- Instalator kopiujący narzędziem `package/installer/build.py` pakuje EXE i GRA2 (ZIP 714 MB). Windows PowerShell 5.1 przeszedł instalację, reinstalację, odinstalowanie bez GameFiles i obie odpowiedzi na ostrzeżenie o innej wersji na kopii ze spacjami oraz polskimi znakami. SHA-256 potwierdził przywrócenie oryginałów.
- Wcześniejsze kopie potwierdziły menu, wejście do kampanii, mapy, testament i instrukcje. Uruchomienie końcowej RC, układ ostatnich etykiet kreatora, długie wiersze zwojów, Proton i wydanie GOG: **NIEPOTWIERDZONE**.
- Zachowuj odrębne nazwy stanów i ich lekarstw. Wskazówki składane z dwóch zwojów sprawdzaj wspólnie z kierunkiem, liczbami i kolejnością fragmentów.
