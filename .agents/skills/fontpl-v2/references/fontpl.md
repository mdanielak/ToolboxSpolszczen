# FontPL — polecenia (skill fontpl-v2)

FontPL dorabia brakujące `ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ` w pliku fontu (TTF/OTF/TTC/WOFF, TrueType i CFF)
**w kroju projektanta**: znaki bierze z tego samego fontu (kreska z `é`, kropka znad `i`,
lustro grawisu), a gdy nie ma dawcy, rysuje je modelem dopasowanym do prawdziwych krojów.
Szerokości = litery bazowe, kerning i GDEF dziedziczone, bit strony kodowej 1250 ustawiony.
Nie pisz własnych skryptów dorabiających glify — to kosztuje dziesiątki tysięcy tokenów
i daje gorsze, niepowtarzalne wyniki.

## Wywołanie

Kod: `<toolbox>/FontPL` (ścieżka toolboxa z `.agents/TOOLBOXSPOLSZCZEN.txt`,
`.codex/TOOLBOXSPOLSZCZEN.txt` lub `.claude/TOOLBOXSPOLSZCZEN.txt`). Interpreter: wspólny `<toolbox>/.venv` (od `requirements-tools.txt`
z `skia-pathops` i `numpy`); jeśli `import pathops` się nie udaje, użyj `<toolbox>/FontPL/.venv`,
a gdy go nie ma — zaproponuj `pip install -r requirements-tools.txt` we wspólnym `.venv`.
Po pełnej ścieżce, bez zmiany CWD i bez `PYTHONPATH` (Windows: `.venv\Scripts\python.exe`):
`"<toolbox>/.venv/bin/python" "<toolbox>/FontPL/run_fontpl.py" <polecenie>` — niżej `fontpl`.

1. `fontpl sprawdz work/fonts/` — OK / CZĘŚCIOWO / NIE, wykrywa też atrapy (`ą` → `a`, pusty glif)
   oraz wadliwe ogonki projektanta (`wadliwy ogonek`: odłączony albo przerośnięty).
2. `fontpl napraw work/fonts/Font.ttf -o work/fonts/pl --podglad` — raport mówi przy każdej
   literze, skąd znak: `font`, `bliźniak` (pełna wersja kroju z systemu lub `--blizniaki DIR`),
   `rysowany`. Jeśli pełną wersję kroju da się pobrać (np. Google Fonts), pobierz ją do
   `work/fonts/twin/` i podaj `--blizniaki work/fonts/twin` — to zawsze najlepszy wynik.
   Przydatne flagi: `--przebuduj-ogonki` (wymusza odrysowanie wszystkich `ąęĄĘ` z czystych baz),
   `--poszerz-l` (poszerza komórkę `ł`/`Ł`, gdy ukośna kreska wystaje poza
   obrys litery bazowej), `--instancja OSIE` (tworzy statyczną instancję fontu zmiennego `fvar`
   przed naprawą, np. `wght=700` lub `default`), `--usun-bitmapy` (usuwa osadzone bitmapy
   `EBDT`/`EBLC`/`CBDT`/`CBLC`/`sbix`), `--nadpisz-nieuzywane` (nadpisuje nieużywane/PUA/CJK sloty
   przy limicie 65 535 glifów), `--male-z-wielkich` (w fontach bez małych `a..z` mapuje `ą..ż` na
   wielkie `Ą..Ż`). Te same opcje przyjmuje też `unity-napraw`.
3. Akceptacja wyglądu: PNG z `podglad` / `--podglad` (jak w SKILL.md) — zawiera też sekcję
   96 px par litera bazowa vs PL oraz podświetlenie dorobionych znaków.
4. Atlasy (TMP statyczny, BMFont, bitmapy): `fontpl glify Font_PL.ttf --rozmiar 64 --sdf 8 -o work/atlas/`
   — PNG każdej litery (SDF w konwencji TMP: `--sdf` = Padding) + `glyphs.json` z metrykami;
   lista `skipped` w `glyphs.json` to znaki, których font nie ma — sprawdź ją.

## Gra Unity — najpierw całość jednym poleceniem

1. `fontpl unity-fonty "<katalog gry>"` — rekonesans całej gry w kilka sekund (bundle
   Addressables: pierwszy raz kilka minut, potem cache): fonty z osadzonym TTF (zasoby `Font`)
   i atlasy TextMeshPro z brakującymi literami, trybem (statyczny/dynamiczny), fontem źródłowym,
   fallbackami i liczbą komponentów tekstu, które ich używają. `--json` dla skryptów.
   Fonty innych alfabetów (JP/KR/SC/TC, tajski…) są tylko raportowane.
2. `fontpl unity-napraw "<katalog gry>" -o work/fonts/unity` — naprawia wszystko naraz na kopiach:
   TTF w zasobach `Font` (FontPL), atlasy statyczne w nowym (`m_GlyphTable`/`m_CharacterTable`)
   i starym (`m_glyphInfoList`, TMP < 1.4) formacie (z naprawionego fontu źródłowego albo złożone
   w atlasie), a z `--napraw-dynamiczne` także dynamiczne atlasy TMP (`m_IsReadable=True`,
   osadzenie tekstur z `.resS` inline, `m_IsMultiAtlasTexturesEnabled=1`), oraz katalog Addressables
   (niezgodność aktywnego CRC przerywa aktualizację wpisu i zgłasza błąd). Wynik: zmienione pliki w ścieżkach względem katalogu gry (gotowe `files` dla
   instalatora), `podglad/*.png` do akceptacji wyglądu i `FONT-raport.md` (szkic `docs/FONT.md`).
   Ponowny odczyt zapisanych plików jest automatyczny. `--tylko NAZWA` / `--pomin NAZWA` zawężają zakres.
3. Pliki `.assets` bez typetree czytane są generatorem typetree z DLL gry (`TypeTreeGeneratorAPI`
   we wspólnym `.venv`), a gdy ten nie obsługuje gry (np. nowsze IL2CPP) — strukturą font assetu
   TMP pożyczoną z bundla tej samej gry. „NIECZYTELNY” zostaje tylko, gdy obie drogi zawiodą
   (powód jest w raporcie). Stary format TMP (`m_glyphInfoList`, TMP < 1.4) jest obsługiwany
   obok nowego (`m_GlyphTable`/`m_CharacterTable`) w `tmp-lista`, `tmp-wstaw`, `tmp-podglad`
   i `unity-napraw`.
4. Dalsza integracja (fallbacki, które etykiety używają którego fontu w runtime) — jak w SKILL.md.

## TextMeshPro: statyczny atlas w bundlu / `.assets`

Nie pisz własnego patchera atlasu — FontPL robi to sam (UnityPy, wspólny `.venv`):

1. `fontpl tmp-lista <bundle lub .assets>...` — font assety TMP (nowy format
   `m_GlyphTable`/`m_CharacterTable` i stary `m_glyphInfoList`, TMP < 1.4), tryb
   (statyczny/dynamiczny), rozmiar atlasu, punkt próbkowania, padding, tryb renderu, obecność
   fontu źródłowego i brakujące litery (kod 3, gdy czegoś brakuje). Pliki `.assets` bez typetree:
   `--typetree-z <bundle z TMP>`.
2. `fontpl tmp-wstaw <plik> --ttf Font_PL.ttf -o work/fonts/patched/<plik> [--asset "Nazwa SDF"]`
   — renderuje brakujące litery w konwencji TMP (prostokąt i metryki jak FreeType, SDF
   z rozpiętością padding + 1 — zgodność z atlasem z edytora ≈ 3/255 na piksel), pakuje je
   w wolne miejsce atlasu (gdy brak — podwaja wysokość i aktualizuje `_TextureHeight`
   materiałów), dopisuje tablice glifów i znaków (także stary `m_glyphInfoList`, TMP < 1.4)
   i dziedziczy kerning po literze bazowej. Oryginał jest czytany z miejsca i nigdy nienadpisywany;
   wynik jest od razu otwierany ponownie i sprawdzany. `--ttf` to font z kompletem liter:
   oryginalny TTF gry albo wynik `fontpl napraw`.
3. `fontpl tmp-podglad work/fonts/patched/<plik> -o work/fonts/tmp.png [--asset …]` — napis
   złożony z samego atlasu (to, co pokaże TMP; obsługuje też stary format `m_glyphInfoList`)
   do akceptacji wyglądu.

Addressables: po zmianie bundla zaktualizuj CRC/rozmiar w katalogu (lekcje Unity). Assety
dynamiczne z fontem źródłowym zwykle wystarczy uzupełnić w TTF (przy problemach użyj
`unity-napraw --napraw-dynamiczne`: `m_IsReadable=True`, tekstury z `.resS` inline,
`m_IsMultiAtlasTexturesEnabled=1`); statyczne wymagają `tmp-wstaw`.

## Gdy gra ma tylko atlas (brak TTF/OTF)

Statyczny atlas TMP z `m_SourceFontFile = 0` (`tmp-lista` pokazuje „źródłowy font: nie”):
najpierw poszukaj fontu źródłowego (nazwa kroju z `m_FaceInfo`, pliki gry, pełna wersja w sieci)
i użyj `tmp-wstaw --ttf`. Bez niego uruchom `tmp-wstaw` **bez `--ttf`**: litera bazowa zostaje
piksel w piksel z atlasu, a FontPL dorysowuje tylko znak — kreski i kropki kopiowane
bezpośrednio z kafelków dawców w atlasie (`ó`/`Ó`, kropka nad `i`), ogonki i kreskę `ł`
modelem dopasowanym do kroju odtworzonego z atlasu z adaptacyjną skalą rekonstrukcji.
Raport podaje źródło każdego znaku. **Nie odtwarzaj TTF z atlasu ręcznie**
(marching squares → TTF → SDF zaokrągla rogi i kosztuje dziesiątki kroków).

## Granice

Fonty zmienne (`fvar`/CFF2) bez `--instancja OSIE` (np. `wght=700` lub `default`) są blokowane;
`--instancja` tworzy statyczną instancję przed naprawą (także w `unity-napraw`). Font z 65 535
glifami wymaga `--nadpisz-nieuzywane` (odzyskuje sloty nieużywane lub z zakresów PUA/CJK). Nowe
glify nie mają hintingu. Ostrzeżenie „poniżej descendera” / „powyżej ascendera” = silnik może przyciąć
znak. FontPL zapisuje statyczne atlasy TMP w nowym (`m_GlyphTable`/`m_CharacterTable`, także
multi-atlas i zewnętrzne tekstury `FileID != 0`) i starym (`m_glyphInfoList`, TMP < 1.4) formacie
(`tmp-wstaw`, `unity-napraw`), naprawia dynamiczne atlasy TMP (`--napraw-dynamiczne`) oraz
przelicza katalogi Addressables (`catalog.bin` oraz `catalog.json`, w tym z przesuwaniem offsetów
`m_EntryDataString`), ale nie paki innych silników — integracja jak w SKILL.md.

## Wariant adaptacyjny od 0.3.0

Polecenia `napraw`, `unity-napraw`, `tmp-wstaw` i `tmp-podglad` obsługują
`--adaptacyjne-znaki`. W wektorach zmienia proporcje rysowanego ł/Ł i dopasowuje
ogonek do wydłużeń dolnych. W bitmapach z prostokątem A, E, L lub Z wyższym niż
14 px skaluje kreski, ogonki i przekreślenia oraz kopiuje cieniowanie kropki z i.
Dla mniejszych bitmap zachowuje kompaktowe wzory. Przy zapisie użyj tych samych
flag co na wybranym podglądzie. Pozostaw tryb domyślny, jeśli efekt nie jest lepszy.

## Małe bitmapy TMP od wersji 0.2.0

```powershell
fontpl tmp-podglad gra.assets --asset Options --warianty -o porownanie.png
fontpl tmp-wstaw gra.assets --asset Options --pixel-art B -o wynik/gra.assets
fontpl unity-napraw GRA -o wynik-unity --profile-bitmap bitmapy.json
```

Dla assetów bez typetree dodaj do obu poleceń TMP `--typetree-z PLIK`.
Porównanie pokazuje oryginalne litery i przebudowane polskie znaki w skali 1× i 5×.
Zwykły zapis uzupełnia braki. Aby ujednolicić również istniejące litery w wybranym
atlasie, użyj świadomie `tmp-wstaw --przebuduj` z opcjonalnym `--znaki óÓ`.
Wybór wariantu A/B/C wprost daje składaniu bitmap pierwszeństwo przed TTF dla atlasów rastrowych.

- `auto` wybiera B przy składaniu bez TTF, gdy najwyższy dostępny glif z AEae ma do 24 px.
  Flaga `--rysowane-akcenty` zachowuje dotychczasowe składanie w trybie auto.
- A pobiera kreskę z ó, é, á lub ú w odpowiedniej wielkości, jeśli da się ją wydzielić.
- B rysuje krótką kreskę w dwóch rzędach i krótki ogonek.
- C korzysta z tonów pośrednich w obrysowanych bitmapach. Przy ograniczonej palecie
  warianty mogą wyglądać podobnie.
- `off` wybiera dotychczasowy sposób generowania. Tryby SDF mają własną ścieżkę.

Przykład pliku UTF-8 `bitmapy.json` z ustawieniami nadrzędnymi dla dokładnych nazw assetów

```json
{"Options": "B", "Options_White_Clear": "C"}
```

Sprawdź po zapisie oryginalne piksele RGBA, kolor konturu i metryki.
Kompresja tekstury przez silnik może zmieniać kolory. W formatach z indeksami palety
adapter odpowiada za odczyt i zapis. Funkcja `fontpl.pixel_art.add_mark` przyjmuje
bitmapę, maskę widoczności, maskę rdzenia, znak oraz wartości tuszu i obrysu.
Zwraca bitmapę i przesunięcia lewego oraz górnego brzegu. Opcjonalne argumenty
`foot`, `shades` i `donor` określają maskę stopy, trzy odcienie od ciemnego do jasnego
oraz maskę akcentu. Indeks 0 oznacza tło.
