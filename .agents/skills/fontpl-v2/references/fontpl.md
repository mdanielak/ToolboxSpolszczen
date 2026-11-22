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

1. `fontpl sprawdz work/fonts/` — OK / CZĘŚCIOWO / NIE, wykrywa też atrapy (`ą` → `a`, pusty glif).
2. `fontpl napraw work/fonts/Font.ttf -o work/fonts/pl --podglad` — raport mówi przy każdej
   literze, skąd znak: `font`, `bliźniak` (pełna wersja kroju z systemu lub `--blizniaki DIR`),
   `rysowany`. Jeśli pełną wersję kroju da się pobrać (np. Google Fonts), pobierz ją do
   `work/fonts/twin/` i podaj `--blizniaki work/fonts/twin` — to zawsze najlepszy wynik.
3. Akceptacja wyglądu: PNG z `--podglad` (jak w SKILL.md).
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
   TTF w zasobach `Font` (FontPL), atlasy statyczne (z naprawionego fontu źródłowego albo
   złożone w atlasie), katalog Addressables (CRC przeliczone metodą sprawdzoną na oryginale;
   wyzerowane tylko gdy nie da się go odtworzyć — z ostrzeżeniem). Wynik: zmienione pliki
   w ścieżkach względem katalogu gry (gotowe `files` dla instalatora), `podglad/*.png`
   do akceptacji wyglądu i `FONT-raport.md` (szkic `docs/FONT.md`). Ponowny odczyt
   zapisanych plików jest automatyczny. `--tylko NAZWA` / `--pomin NAZWA` zawężają zakres.
3. Pliki `.assets` bez typetree czytane są generatorem typetree z DLL gry (`TypeTreeGeneratorAPI`
   we wspólnym `.venv`), a gdy ten nie obsługuje gry (np. nowsze IL2CPP) — strukturą font assetu
   TMP pożyczoną z bundla tej samej gry. „NIECZYTELNY” zostaje tylko, gdy obie drogi zawiodą
   (powód jest w raporcie). Stary format TMP (`m_glyphInfoList`) jest tylko raportowany.
4. Dalsza integracja (fallbacki, które etykiety używają którego fontu w runtime) — jak w SKILL.md.

## TextMeshPro: statyczny atlas w bundlu / `.assets`

Nie pisz własnego patchera atlasu — FontPL robi to sam (UnityPy, wspólny `.venv`):

1. `fontpl tmp-lista <bundle lub .assets>...` — font assety TMP, tryb (statyczny/dynamiczny),
   rozmiar atlasu, punkt próbkowania, padding, tryb renderu, obecność fontu źródłowego
   i brakujące litery (kod 3, gdy czegoś brakuje). Pliki `.assets` bez typetree:
   `--typetree-z <bundle z TMP>`.
2. `fontpl tmp-wstaw <plik> --ttf Font_PL.ttf -o work/fonts/patched/<plik> [--asset "Nazwa SDF"]`
   — renderuje brakujące litery w konwencji TMP (prostokąt i metryki jak FreeType, SDF
   z rozpiętością padding + 1 — zgodność z atlasem z edytora ≈ 3/255 na piksel), pakuje je
   w wolne miejsce atlasu (gdy brak — podwaja wysokość i aktualizuje `_TextureHeight`
   materiałów), dopisuje glyph/character table i dziedziczy kerning po literze bazowej.
   Oryginał jest czytany z miejsca i nigdy nienadpisywany; wynik jest od razu otwierany
   ponownie i sprawdzany. `--ttf` to font z kompletem liter: oryginalny TTF gry albo wynik
   `fontpl napraw`.
3. `fontpl tmp-podglad work/fonts/patched/<plik> -o work/fonts/tmp.png [--asset …]` — napis
   złożony z samego atlasu (to, co pokaże TMP) do akceptacji wyglądu.

Addressables: po zmianie bundla zaktualizuj CRC/rozmiar w katalogu (lekcje Unity). Assety
dynamiczne z fontem źródłowym zwykle wystarczy uzupełnić w TTF; statyczne wymagają `tmp-wstaw`.

## Gdy gra ma tylko atlas (brak TTF/OTF)

Statyczny atlas TMP z `m_SourceFontFile = 0` (`tmp-lista` pokazuje „źródłowy font: nie”):
najpierw poszukaj fontu źródłowego (nazwa kroju z `m_FaceInfo`, pliki gry, pełna wersja w sieci)
i użyj `tmp-wstaw --ttf`. Bez niego uruchom `tmp-wstaw` **bez `--ttf`**: litera bazowa zostaje
piksel w piksel z atlasu, a FontPL dorysowuje tylko znak — kreski i kropki z dawców w atlasie
(`ó`/`Ó`, kropka nad `i`), ogonki i kreskę `ł` modelem dopasowanym do kroju odtworzonego
z atlasu. Raport podaje źródło każdego znaku. **Nie odtwarzaj TTF z atlasu ręcznie**
(marching squares → TTF → SDF zaokrągla rogi i kosztuje dziesiątki kroków).

## Granice

Fonty zmienne (`fvar`/CFF2) — najpierw instancja statyczna. Font z 65 535 glifami nie przyjmie
nowych. Nowe glify nie mają hintingu. Ostrzeżenie „poniżej descendera” = silnik może przyciąć
ogonek. FontPL zapisuje statyczne atlasy TMP (`tmp-wstaw`), ale nie paki innych silników ani katalogów Addressables — integracja jak w SKILL.md.
