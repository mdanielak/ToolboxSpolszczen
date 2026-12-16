# FontPL

Dorabia brakujące polskie litery `ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ` w fontach gier — **w kroju projektanta**:
znaki diakrytyczne bierze z tego samego fontu, a kiedy font nie ma od kogo ich wziąć, rysuje je
modelem dopasowanym do 98 krojów z prawdziwymi polskimi literami.

Obsługuje TTF, OTF (CFF), TTC/OTC, WOFF/WOFF2 oraz fonty pikselowe. Daje też podgląd do akceptacji,
glify do atlasów (bitmapa albo SDF w konwencji TextMeshPro) z metrykami i **wstawia litery wprost do
statycznych atlasów TextMeshPro** w bundlach i plikach `.assets` Unity — także wtedy, gdy gra nie ma
pliku fontu (litery składane w atlasie).

W ToolboxSpolszczen to domyślny skill fontów `fontpl-v2` (najpierw sprawdza polskie znaki, generuje
tylko brakujące; polecenia: `.agents/skills/fontpl-v2/references/fontpl.md`). Dawny skill bez FontPL
to `deprecated-fontpl` — tylko na wyraźne polecenie.

## Instalacja

Python 3.10+.

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt      # Windows: .venv\Scripts\python.exe
```

W toolboxie wystarczy wspólny `.venv` (`requirements-tools.txt` ma `skia-pathops` i `numpy`);
polecenia `tmp-*` wymagają `UnityPy` (też we wspólnym `.venv`).

## Użycie

```sh
python run_fontpl.py sprawdz FONT_LUB_KATALOG...          # co font naprawdę ma
python run_fontpl.py napraw Font.ttf -o out --podglad       # dorób brakujące litery
python run_fontpl.py podglad out/Font.ttf --przed Font.ttf -o podglad.png
python run_fontpl.py glify out/Font.ttf --rozmiar 64 --sdf 8 -o atlas/

# cała gra Unity: rekonesans i naprawa jednym poleceniem (oryginał tylko czytany)
python run_fontpl.py unity-fonty "/ścieżka/do/gry"
python run_fontpl.py unity-napraw "/ścieżka/do/gry" -o work/fonts/unity
python run_fontpl.py katalog-aa aa/catalog.bin --bundle STARY.bundle=NOWY.bundle -o work/catalog.bin

# TextMeshPro (Unity): oryginał tylko czytany, wynik w nowym pliku, od razu ponownie sprawdzany
python run_fontpl.py tmp-lista Data/StreamingAssets/aa/*/*.bundle
python run_fontpl.py tmp-wstaw X.bundle --ttf out/Font.ttf -o work/X.bundle --asset "Font SDF"
python run_fontpl.py tmp-wstaw X.bundle -o work/X.bundle --asset "Font SDF"   # bez TTF: z atlasu
python run_fontpl.py tmp-podglad work/X.bundle -o tmp.png --asset "Font SDF"
```

`unity-fonty` przegląda całą grę (pliki główne razem, każdy bundle osobno; wynik bundli
w cache): fonty z osadzonym TTF, atlasy TMP, ich użycia i brakujące litery. `unity-napraw`
naprawia to na kopiach: TTF w zasobach `Font`, atlasy statyczne w nowym (`m_GlyphTable`/`m_CharacterTable`)
i starym (`m_glyphInfoList`, TMP < 1.4) formacie, a z `--napraw-dynamiczne` także dynamiczne
atlasy TMP (`m_IsReadable=True`, osadzenie tekstur z `.resS` inline, `m_IsMultiAtlasTexturesEnabled=1`),
katalog Addressables (CRC liczone jak w Unity — CRC32 rozpakowanych bloków, potwierdzone na 40/40
bundlach Windblown — i sprawdzane na oryginale przed zapisem), a wynik zapisuje w ścieżkach
względem katalogu gry z podglądami i `FONT-raport.md`. Dla plików `.assets` bez typetree FontPL
korzysta z `TypeTreeGeneratorAPI`, a zapasowo pożycza strukturę TMP (nowego i starego formatu)
z bundla tej samej gry; dopiero gdy obie drogi zawiodą, atlasy są tylko wykrywane.

`tmp-wstaw` renderuje litery w konwencji TMP (prostokąt i metryki jak FreeType w punkcie
próbkowania, SDF z rozpiętością padding + 1 — zgodność z atlasami z edytora ok. 3/255 na piksel),
pakuje je w wolne miejsce atlasu, a gdy go brak — podwaja wysokość i poprawia `_TextureHeight`
materiałów; dopisuje tablice glifów i znaków (nowy format `m_GlyphTable`/`m_CharacterTable` oraz
stary `m_glyphInfoList`, TMP < 1.4) i dziedziczy kerning po literze bazowej. Bez `--ttf` litera
bazowa zostaje piksel w piksel z atlasu, a FontPL dorysowuje tylko znak (kreskę i kropkę
kopiowaną bezpośrednio z kafelków dawców w atlasie, ogonek i kreskę `ł` z modelu na kroju
odtworzonym z atlasu z adaptacyjną skalą rekonstrukcji). Katalog Addressables (CRC/rozmiar
bundla) trzeba zaktualizować osobno. Stary format TMP (`m_glyphInfoList`, TMP < 1.4) jest
obsługiwany obok nowego w `tmp-lista`, `tmp-wstaw`, `tmp-podglad` i `unity-napraw`.

| `napraw` | |
|---|---|
| `-o KATALOG` | zapis do katalogu (domyślnie obok: `*_PL.ttf`); odmawia, gdy wynik nadpisałby oryginał albo dwa fonty o tej samej nazwie trafiłyby do jednego pliku |
| `--w-miejscu` | nadpisz plik, kopia jako `*.orig` |
| `--znaki ąę` | tylko wybrane litery |
| `--przebuduj` | złóż od nowa także litery, które font już ma |
| `--przebuduj-ogonki` | złóż od nowa wszystkie glify z ogonkiem (`ąęĄĘ`) z czystych baz |
| `--blizniaki DIR` | gdzie szukać pełnej wersji tego samego kroju (domyślnie fonty systemowe) |
| `--bez-blizniaka` | nie szukaj pełnej wersji |
| `--poszerz-l` | poszerza komórkę `ł`/`Ł`, gdy ukośna kreska wystaje poza obrys litery bazowej |
| `--instancja OSIE` | tworzy statyczną instancję fontu zmiennego (`fvar`) przed naprawą (np. `wght=700` lub `default`) |
| `--usun-bitmapy` | usuwa osadzone bitmapy (`EBDT`/`EBLC`/`CBDT`/`CBLC`/`sbix`) |
| `--nadpisz-nieuzywane` | przy limicie 65 535 glifów nadpisuje nieużywane / PUA / CJK sloty zamiast dodawać nowe |
| `--male-z-wielkich` | w fontach bez małych liter `a..z` mapuje brakujące `ą..ż` na `Ą..Ż` |
| `--podglad` | zapisz też PNG przed/po (z sekcją 96 px par litera bazowa vs PL i podświetleniem dorobionych znaków) |

| `unity-napraw` | |
|---|---|
| `--napraw-dynamiczne` | naprawia dynamiczne atlasy TMP (`m_IsReadable=True`, osadzenie tekstur z `.resS` inline, `m_IsMultiAtlasTexturesEnabled=1`) |
| `--rysowane-akcenty`, `--bez-lustra-grawisu`, `--przebuduj-ogonki`, `--poszerz-l`, `--instancja OSIE`, `--usun-bitmapy`, `--nadpisz-nieuzywane`, `--male-z-wielkich` | przekazywane do naprawy osadzonych fontów TTF i składania w atlasach TMP |

Rozszerzony podgląd (`podglad` oraz `napraw --podglad`) zawiera sekcję 96 px par litera bazowa
vs PL oraz podświetlenie dorobionych znaków. `sprawdz` kończy się kodem 3, gdy czegoś brakuje
lub wykryje wadliwy ogonek projektanta (`wadliwy ogonek`: odłączony albo przerośnięty, który
`napraw` automatycznie naprawia) — nadaje się do skryptów.

## Skąd się biorą znaki

Od najlepszego źródła (raport `napraw` podaje je przy każdej literze):

1. **bliźniak** — ten sam krój i styl w pełnej wersji (np. w systemie). Używany tylko wtedy, gdy
   litera bazowa jest identyczna (IoU ≥ 0,985) — nie mieszamy rysunków dwóch wersji kroju.
2. **font** — znak wycięty z gotowej litery tego fontu (`é` − `e` daje kreskę projektanta),
   znak samodzielny (`U+0301`, `´`, `˛`), lustro własnego grawisu, kropka znad `i`. Dawcy
   kolizyjni (`gap <= 0`), przerośnięci oraz odłączone ogonki są odrzucane; ogonek z wersalika
   (`Ą`/`Ę`) użyty pod minuskułą jest skalowany do `x_height / cap_height`.
3. **rysowany** — ogonek i kreska `ł` z modeli dopasowanych do prawdziwych krojów (osobno dla
   krojów bezszeryfowych, szeryfowych i cienkich odręcznych `stem < 0,055 em` z proporcjonalną
   głębokością przy niskim `x_height`), kreska i kropka — z grubości laski kroju. Przy
   asymetrycznej stopie (`foot`) skanowane jest dolne `18%` prawej strony litery, a po
   dołączeniu ogonka sprawdzany jest ciągły styk z literą bazową.
   Decyduje **szeryfowość**, nie pochylenie: pochylony bezszeryfowy (oblique) to wciąż
   bezszeryfowy, a jego ogonek rysujemy jak w bezszeryfowym i tylko przechylamy.
   Pochylenie rozpoznawane jest z konturów, więc oblique liczy się jak kursywa.

Zasady ustawienia, zmierzone na 98 krojach z prawdziwymi polskimi literami:

* litera ze znakiem ma **dokładnie szerokość litery bazowej** — ogonek może wystawać (tak robią
  wszystkie zmierzone kroje); `ł` też zostaje w komórce `l` (projektanci poszerzają ją tylko
  w 39 krojach na 98, a kreska i tak wystaje w lewo — tak jak u nich; opcjonalne `--poszerz-l`
  poszerza komórkę `ł`/`Ł`, gdy ukośna kreska wystaje poza obrys litery bazowej),
* kreski nad minuskułami stoją na jednej wysokości, jak w `é`/`ó`; poziomo według tabeli dla
  każdej litery (nad `c` wyraźnie bardziej w prawo niż nad `o`, nad `N` prawie na środku),
* przenosząc kreskę z litery dawcy (np. z `é` na `ć`) bierzemy pod uwagę, jak ten krój sam
  ustawia kreski: dla każdej pary (dawca, cel) mediana położenia + część odchylenia dawcy,
  mierzona względem środka optycznego albo środka ramki litery — tego, który lepiej przewidywał
  położenie na kalibracyjnej części korpusu (`fontpl/accent_transfer.py`,
  `tools/fit_accent_transfer.py`; np. É→Ó: korelacja odchyleń +0,87 względem środka ramki),
* kropka `ż` to kropka znad `i` — ten sam rozmiar i ta sama wysokość; kropka `Ż` ma środek
  na wysokości środka kreski `Ó`,
* kreska `ł` ma grubość **poziomej belki** `H` (nie laski — w krojach kontrastowych to duża różnica),
  a jej wysięg za laskę jest **stały w em** (`ł` ok. 0,095 em w każdą stronę, `Ł` ok. 0,1 em w lewo
  i 0,18 em w prawo): w 98 krojach długość kreski nie zależy od grubości laski,
* cedylla nigdy nie jest ogonkiem (zawija się w drugą stronę).

Nowa litera dziedziczy kerning litery bazowej (GPOS i stara tabela `kern`) oraz klasę GDEF.
Ustawiany jest bit strony kodowej 1250 w `OS/2` (Windows/GDI sprawdza go przy polskim tekście).
Kontury stykające (ogonek, `ł`/`Ł`) są scalane bez nakładek i fałszywych otworów na styku,
a znaki rozłączne nad literą (akut, kropka) zachowują surowe kontury litery bazowej bez
upraszczania otworów (np. `O` → `Ó` zachowuje wewnętrzne światło nawet przy niespójnym nawinięciu).
W fontach pikselowych znaki leżą na siatce pikseli, a kontury litery bazowej zostają nietknięte.
Plik po zapisie jest otwierany od nowa i sprawdzany.

## Jakość

`tools/benchmark.py` usuwa polskie litery z krojów, które je mają (jak w fontach gier: zostaje samo
ASCII albo Latin-1), odbudowuje je i porównuje z oryginałem projektanta (IoU konturów i szerokości).
Kończy się podziałem na style — jakość rysowanych znaków różni się o połowę między
bezszeryfowymi, szeryfowymi i pochyłymi. Wyniki dla aktualnych modeli: zob. sekcję „Wyniki”
na końcu.

**Miara liczona na pokryciu, nie na geometrii boolowskiej** (`fontpl/coverage.py`). Kontury są
rozkładane na odcinki i dla każdego wiersza siatki (1000 px/em) liczone są dokładne odcinki tuszu
wg reguły nonzero — tej samej, której używają TrueType i CFF. „Znak” to `max(0, litera − litera
bazowa)` na pokryciu: wspólne krawędzie znoszą się liczbowo, więc nie zostają szwy, a wynik nie
może przekroczyć 1. Wcześniejsza miara na `union`/`difference` ze skia-pathops potrafiła zwrócić
pole większe niż cała litera (zob. `docs/archiwum/AUDYT-CLAUDE-2026-11-21.md`).

| miara | co mierzy | po co |
|---|---|---|
| IoU litery | cała litera | główny wskaźnik jakości |
| IoU znaku | litera minus litera bazowa projektanta (po obu stronach) | surowa miara samego znaku |
| IoU w pasie | całe litery w wierszach, w których leży znak | znak z kontekstem, symetrycznie |

Kalibracja (`tools/calibrate.py`) optymalizuje IoU znaku liczone tą samą metodą
(`measure.MarkTarget`) — miara jest ciągła wobec parametrów modelu. Domyślnie kalibruje tylko na
części **`train`** korpusu: linie rysunku z `corpus.HOLDOUT` (Liberation Sans/Serif, P052, URW
Gothic, Noto Serif, DejaVu Sans Mono, Z003 — 29 krojów) są **sprawdzianem**, którego modele nie
widzą (`--split test` w benchmarku). Klony i warianty (FreeSans = Nimbus Sans, „Display”) trafiają
do tej samej części.

Narzędzia porównawcze (wszystkie korzystają z `fontpl/measure.py`, więc liczby opisują to samo):

```sh
python tools/benchmark.py /usr/share/fonts --mode ascii          # statystyki
python tools/benchmark.py /usr/share/fonts --mode latin1 --zostaw-akcenty
python tools/raster_check.py /usr/share/fonts                     # kontrola rastrowa (FreeType)
python tools/show_cases.py out.png --worst 12                     # najgorsze przypadki
python tools/show_cases.py out.png "Nimbus Roman Italic:ĄĘ"      # wybrane ręcznie
```

* `--zostaw-akcenty` zostawia w foncie akcenty z Latin-1, ale zabiera `ó`/`Ó` — wtedy te litery
  trzeba zbudować z innego dawcy kreski (np. z `é`) i widać, jak dobrze FontPL przenosi kreskę
  z dawcy na nową literę.
* `tools/raster_check.py` liczy tę samą jakość **niezależnie** — rasteryzacją FreeType
  (Pillow) gotowego fontu, czyli tak, jak zobaczy go gra.
* `tools/show_cases.py --worst N` bierze N najgorszych przypadków z benchmarku; czerwony to
  rysunek projektanta, czarny to wynik FontPL.

## Granice

* fonty zmienne (`fvar`, CFF2) bez `--instancja OSIE` są odrzucane; podanie `--instancja OSIE`
  (np. `wght=700` lub `default`) tworzy przed naprawą instancję statyczną (także w `unity-napraw`),
* font z 65 535 glifami wymaga `--nadpisz-nieuzywane` (nadpisuje nieużywane / PUA / CJK sloty),
* nowe glify nie mają hintingu; tabele `hdmx`/`LTSH`/`DSIG` są usuwane (opcjonalne, nieaktualne po zmianie),
* z zasobów silników FontPL zapisuje atlasy TextMeshPro w nowym (`m_GlyphTable`/`m_CharacterTable`,
  również multi-atlas i zewnętrzne tekstury z `m_FileID != 0`)
  i starym (`m_glyphInfoList`, TMP < 1.4) formacie (`tmp-wstaw`, `unity-napraw`), dynamiczne
  atlasy TMP z `--napraw-dynamiczne` (`unity-napraw`) oraz katalogi Addressables (`katalog-aa`,
  również z przeliczeniem offsetów `m_EntryDataString` w `catalog.json`);
  paki innych silników są poza zakresem.

## Dla deweloperów

```
fontpl/        pakiet: polish (litery), profile (pomiary kroju), donors (znaki z fontu),
               synth (modele rysowane), compose (składanie), writer (zapis tabel), fix (całość),
               inspect (diagnoza), corpus (wyszukiwanie fontów), render (podgląd, glify, SDF),
               coverage (pole na pokryciu siatki), measure (wspólna logika pomiaru),
               raster (miara FreeType), accent_transfer (tabele przenoszenia kreski),
               tmp_atlas (atlas TextMeshPro bez Unity), unity_tmp (UnityPy),
               unity_game (cała gra: rekonesans, naprawa), addressables (katalog, CRC), cli
tools/         benchmark.py, raster_check.py, calibrate.py (scipy), fit_accent_transfer.py,
               measure_anchors.py, debugdraw.py, show_cases.py (podgląd „projektant vs FontPL")
tests/         python -m unittest discover -s tests
```

Kalibracja modeli (`tools/calibrate.py`) ma cache listy fontów wzorcowych, wczesne zatrzymanie
(`--patience`), wybór celu (`--strata mean|trimmed|median`), podział `--split` i tryb `--eval`
(ocena modelu bez optymalizacji — np. `--split test --eval --start k=v,...`). Nowy model wchodzi
do `synth.py` tylko wtedy, gdy jest lepszy **na sprawdzianie**, nie na danych kalibracji.
Lint: `ruff check .` (konfiguracja w `ruff.toml`); CI: `.github/workflows/fontpl.yml`.

Pomysły podpatrzone w OgonekFix (bez kodu): cedylla ≠ ogonek, wykrywanie atrap, scalanie konturów,
lustro grawisu jako kreska, pełna wersja kroju z systemu jako źródło.

## Wyniki

98 krojów z systemu (DejaVu, Liberation, Noto, URW/GhostScript, FreeFont), polskie litery usunięte
i odbudowane, miara na pokryciu (21.11.2026). IoU: 1,0 = kontur identyczny z rysunkiem projektanta;
„znak” to tylko to, co dorobione ponad literę bazową — miara surowa (przesunięcie kreski o 2% em
obniża ją wyraźnie).

| tryb | IoU litery | IoU znaku (śr. / mediana) | poniżej 0,10 |
|---|---|---|---|
| ASCII (brak jakichkolwiek akcentów) | 0,923 | 0,557 / 0,577 | 47 z 1764 |
| Latin-1 (`é`, `ó` w foncie) | 0,930 | 0,612 / 0,630 | 38 z 1568 |
| Latin-1 bez `ó`/`Ó` (`--zostaw-akcenty`) | 0,961 | 0,718 / 0,759 | 8 z 980 |

Na **sprawdzianie** (29 krojów spoza kalibracji tabel i modeli): Latin-1 0,595 (mediana 0,616),
`--zostaw-akcenty` 0,698 (0,719) — wobec 0,620 i 0,726 na części kalibracyjnej, więc tabele
przenoszenia kreski nie są przeuczone.

Mediana IoU znaku wg stylu (Latin-1): bezszeryfowe 0,689, szeryfowe 0,598, szeryfowe pochyłe 0,517.
Najsłabsze są rysowane ogonki w kursywach szeryfowych i kreska `ł` w krojach, w których projektant
stawia ją wyraźnie niżej lub wyżej niż mediana (rozrzut 0,05 wysokości `l`; wysokości nie
przewiduje żadna zmierzona cecha kroju). Najlepszy wynik daje zawsze bliźniak — pełna wersja tego
samego kroju (`--blizniaki`).

Zmiana z 21.11 (przenoszenie kreski z dawcy wg tabeli par), ten sam kod pomiaru, cały korpus:

| | przed | po |
|---|---|---|
| IoU znaku, Latin-1 | 0,601 (mediana 0,620) | **0,612** (0,630) |
| IoU znaku, `--zostaw-akcenty` | 0,691 (0,724) | **0,718** (0,759) |
| `Ó` z dawcy `É` (sprawdzian) | 0,580 | **0,806** |

Kreska `ł`/`Ł` (21.11, wieczór): wysięg w em zamiast w krotnościach laski. W krojach grubych
kreska `ł` była o 59% za długa (teraz 1,02 długości projektanta). ASCII, IoU znaku na sprawdzianie:
`ł` 0,173 → 0,237, `Ł` 0,483 → 0,513; na całym korpusie `ł` 0,367 → 0,395, `Ł` 0,455 → 0,509.

Rekalibracja modeli ogonka i kreski `ł` na części treningowej dała wyniki gorsze na sprawdzianie —
modele zostały bez zmian (szczegóły i ślepe zaułki: `docs/archiwum/AUDYT-CLAUDE-2026-11-21.md`).

Porównanie z OgonekFix (miara z 20.11, operacje boolowskie): IoU całej litery Latin-1 0,928 vs
0,851; zła szerokość `ą` 3 vs 81 na 98, `Ą`/`Ę` 4/3 vs 68/71 (OgonekFix poszerza literę).

## Opcjonalne dopasowanie znaków od 0.3.0

Domyślne proporcje znaków wektorowych pozostają takie jak w 0.2.1. Flaga
`--adaptacyjne-znaki` pozwala porównać inny kąt i położenie przekreślenia ł/Ł
oraz głębokość ogonka dobraną do wydłużeń dolnych g, p, q i y. Jeśli ogonka
nie można połączyć z literą także po zmianie punktu zaczepienia, FontPL zgłasza błąd.

W próbie 74 krojów po ograniczeniu do ASCII średnie pokrycie masek znaków
diakrytycznych (IoU) wzrosło dla ł/Ł z 0,388 do 0,403, a dla ąęĄĘ z 0,455 do 0,477.
W ostatnich 18 krojach spadło odpowiednio z 0,440 do 0,392 i z 0,498 do 0,495.
Dlatego przed wyborem wariantu porównaj oba podglądy w rozmiarze używanym w grze.

W bitmapach TMP flaga skaluje ozdobniki, gdy wysokość prostokąta przynajmniej jednej
z liter A, E, L, Z przekracza 14 pikseli. Wariant A zachowuje kolory i przezroczystość
kropki z i. Podgląd A/B/C odczytuje każdą stronę atlasu raz i składa próbki bez przepakowania.

## Kontrola wyniku od 0.2.1

`napraw` sprawdza kolizje ścieżek przed zapisem i otwiera ponownie plik tymczasowy przed podmianą.
Przy pominiętych literach `napraw` i `glify` zwracają kod 3. W trybie `--w-miejscu`
niepełny wynik pozostawia oryginał na miejscu. `unity-napraw` zwraca kod 1 przy błędzie
naprawy, weryfikacji lub aktualizacji CRC. Przed instalacją popraw przyczynę i ponów generowanie.
CRC wyłączone w oryginale pozostaje wyłączone.

Po zapisie TMP sprawdzane są mapowania, strony, prostokąty, metryki i zawartość glifów.
Dla zmienionych bitmap program porównuje RGBA z obrazem sprzed kodowania tekstury.
Ostrzeżenia o zmianach koloru, jasności i kształcie kresek oraz możliwych kolizjach
przed kerningiem wymagają oceny wizualnej. Przebudowa może ponownie wykorzystać
miejsce glifu o tych samych wymiarach, jeśli jest ono zajmowane tylko przez ten znak.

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
