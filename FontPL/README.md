# FontPL

Dorabia brakujące polskie litery `ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ` w fontach gier — **w kroju projektanta**:
znaki diakrytyczne bierze z tego samego fontu, a kiedy font nie ma od kogo ich wziąć, rysuje je
modelem dopasowanym do 98 krojów z prawdziwymi polskimi literami.

Obsługuje TTF, OTF (CFF), TTC/OTC, WOFF/WOFF2 oraz fonty pikselowe. Daje też podgląd do akceptacji
i glify do atlasów (bitmapa albo SDF w konwencji TextMeshPro) z metrykami.

W ToolboxSpolszczen jest dostępny jako skill `fontpl-v2` (na żądanie; domyślną ścieżką pozostaje
`font-check`).

## Instalacja

Python 3.10+.

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt      # Windows: .venv\Scripts\python.exe
```

## Użycie

```sh
python run_fontpl.py sprawdz FONT_LUB_KATALOG...          # co font naprawdę ma
python run_fontpl.py napraw Font.ttf -o out --podglad       # dorób brakujące litery
python run_fontpl.py podglad out/Font.ttf --przed Font.ttf -o podglad.png
python run_fontpl.py glify out/Font.ttf --rozmiar 64 --sdf 8 -o atlas/
```

| `napraw` | |
|---|---|
| `-o KATALOG` | zapis do katalogu (domyślnie obok: `*_PL.ttf`) |
| `--w-miejscu` | nadpisz plik, kopia jako `*.orig` |
| `--znaki ąę` | tylko wybrane litery |
| `--przebuduj` | złóż od nowa także litery, które font już ma |
| `--blizniaki DIR` | gdzie szukać pełnej wersji tego samego kroju (domyślnie fonty systemowe) |
| `--bez-blizniaka` | nie szukaj pełnej wersji |
| `--podglad` | zapisz też PNG przed/po |

`sprawdz` kończy się kodem 3, gdy czegoś brakuje — nadaje się do skryptów.

## Skąd się biorą znaki

Od najlepszego źródła (raport `napraw` podaje je przy każdej literze):

1. **bliźniak** — ten sam krój i styl w pełnej wersji (np. w systemie). Używany tylko wtedy, gdy
   litera bazowa jest identyczna (IoU ≥ 0,985) — nie mieszamy rysunków dwóch wersji kroju.
2. **font** — znak wycięty z gotowej litery tego fontu (`é` − `e` daje kreskę projektanta),
   znak samodzielny (`U+0301`, `´`, `˛`), lustro własnego grawisu, kropka znad `i`.
3. **rysowany** — ogonek i kreska `ł` z modeli dopasowanych do prawdziwych krojów (osobno dla
   krojów bezszeryfowych i szeryfowych), kreska i kropka — z grubości laski kroju.
   Decyduje **szeryfowość**, nie pochylenie: pochylony bezszeryfowy (oblique) to wciąż
   bezszeryfowy, a jego ogonek rysujemy jak w bezszeryfowym i tylko przechylamy.
   Pochylenie rozpoznawane jest z konturów, więc oblique liczy się jak kursywa.

Zasady ustawienia, zmierzone na 98 krojach z prawdziwymi polskimi literami:

* litera ze znakiem ma **dokładnie szerokość litery bazowej** — ogonek może wystawać (tak robią
  wszystkie zmierzone kroje); `ł` też zostaje w komórce `l` (projektanci poszerzają ją tylko
  w 39 krojach na 98, a kreska i tak wystaje w lewo — tak jak u nich),
* kreski nad minuskułami stoją na jednej wysokości, jak w `é`/`ó`; poziomo według tabeli dla
  każdej litery (nad `c` wyraźnie bardziej w prawo niż nad `o`, nad `N` prawie na środku),
* przenosząc kreskę z litery dawcy (np. z `é` na `ć`) bierzemy pod uwagę, jak ten krój sam
  ustawia kreski: krój stawiający je bardziej centralnie robi tak nad wszystkimi literami
  (korelacja odchyleń 0,5–0,7 między literami w 98 krojach),
* kropka `ż` to kropka znad `i` — ten sam rozmiar i ta sama wysokość; kropka `Ż` ma środek
  na wysokości środka kreski `Ó`,
* kreska `ł` ma grubość **poziomej belki** `H` (nie laski — w krojach kontrastowych to duża różnica),
* cedylla nigdy nie jest ogonkiem (zawija się w drugą stronę).

Nowa litera dziedziczy kerning litery bazowej (GPOS i stara tabela `kern`) oraz klasę GDEF.
Ustawiany jest bit strony kodowej 1250 w `OS/2` (Windows/GDI sprawdza go przy polskim tekście).
Kontury są scalane bez nakładek, więc wyglądają tak samo przy regule nonzero i even-odd.
W fontach pikselowych znaki leżą na siatce pikseli, a kontury litery bazowej zostają nietknięte.
Plik po zapisie jest otwierany od nowa i sprawdzany.

## Jakość

`tools/benchmark.py` usuwa polskie litery z krojów, które je mają (jak w fontach gier: zostaje samo
ASCII albo Latin-1), odbudowuje je i porównuje z oryginałem projektanta (IoU konturów i szerokości).
Kończy się podziałem na style — jakość rysowanych znaków różni się o połowę między
bezszeryfowymi, szeryfowymi i pochyłymi. Wyniki dla aktualnych modeli: zob. sekcję „Wyniki”
na końcu.

Miara IoU oczyszcza oba operandy z wąskich smug, które zostawia odjęcie znaku od litery bazowej
(`C059 Bold`: kontur o polu 26 przy wypełnieniu 0,01). Bez tego skia-pathops liczy `union` tak, że
pole wychodzi rzędu jednostek zamiast pola znaku, a IoU skacze powyżej 1.

**Trzy miary, trzy dobre powody:**

| miara | co mierzy | po co |
|---|---|---|
| IoU litery | cała litera | główny wskaźnik jakości |
| IoU znaku | litera minus litera bazowa | surowa miara samego znaku |
| IoU paścia | znak w paśmie, w którym leży | **gładka** — po niej kalibrujemy |

Miara „znak = litera minus litera bazowa” jest skokowa: gdy narysowany ogonek wchodzi na literę,
znika z niego cały kawałek, a wynik skacze o 0,1 przy zmianie parametru modelu o 0,004 (dwa
praktycznie identyczne modele dawały 0,344 i 0,453). Dlatego kalibracja optymalizuje **miarę
w paśmie** (`fontpl/measure.py:band_iou`): oba kształty przycinane do pionowego zakresu
prawdziwego znaku, bez odejmowania czegokolwiek. Ta sama zmiana parametru daje wtedy
0,3288 → 0,3294 zamiast skoku.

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
* `tools/raster_check.py` liczy tę samą jakość **niezależnie**, na rastrze (FreeType/Pillow):
  glify rasteryzowane do masek bitowych, porównywanych pikselami. Nie ma tu geometrii
  boolowskiej, więc rozjazd z miarą wektorową oznacza problem w jednej z nich. Na pełnym
  korpusie (98 krojów, 1764 pomiary): korelacja rangowa +0,920, średnia różnica −0,045 (raster
  minimalnie pesymistyczny — cienka kreska bywa cieńsza niż piksel).
* `tools/show_cases.py --worst N` bierze N najgorszych przypadków z benchmarku; czerwony to
  rysunek projektanta, czarny to wynik FontPL.

## Granice

* fonty zmienne (`fvar`, CFF2) — najpierw zrób instancję statyczną,
* font z 65 535 glifami nie przyjmie nowych,
* nowe glify nie mają hintingu; tabele `hdmx`/`LTSH`/`DSIG` są usuwane (opcjonalne, nieaktualne po zmianie),
* FontPL nie zapisuje zasobów silnika (bundle Unity, paki Unreal) — daje font i glify do atlasów.

## Dla deweloperów

```
fontpl/        pakiet: polish (litery), profile (pomiary kroju), donors (znaki z fontu),
               synth (modele rysowane), compose (składanie), writer (zapis tabel), fix (całość),
               inspect (diagnoza), corpus (wyszukiwanie fontów), render (podgląd, glify, SDF),
               measure (wspólna logika pomiaru), raster (miara rastrowa), cli
tools/         benchmark.py, raster_check.py, calibrate.py (scipy), measure_anchors.py,
               debugdraw.py, show_cases.py (podgląd „projektant vs FontPL")
tests/         python -m unittest discover -s tests
```

Kalibracja modeli (`tools/calibrate.py`) ma cache listy fontów wzorcowych, wczesne zatrzymanie
(`--patience`) i wybór celu (`--strata mean|trimmed|median`). Pełna kalibracja wszystkich
sześciu modeli mieści się w kilkunastu minutach.

Pomysły podpatrzone w OgonekFix (bez kodu): cedylla ≠ ogonek, wykrywanie atrap, scalanie konturów,
lustro grawisu jako kreska, pełna wersja kroju z systemu jako źródło.

## Wyniki

98 krojów z systemu (DejaVu, Liberation, Noto, URW/GhostScript, FreeFont), polskie litery usunięte
i odbudowane. IoU: 1,0 = kontur identyczny z narysowanym przez projektanta. „Sam znak” to tylko to,
co dorobione ponad literę bazową — miara surowa: przesunięcie kreski o 2% em obniża ją wyraźnie.
„Paście” to ta sama miara w pasie, w którym znak leży — gładka, po niej kalibrujemy modele.

| | FontPL | OgonekFix |
|---|---|---|
| IoU całej litery, font Latin-1 | **0,928** | 0,851 |
| IoU samego znaku, font Latin-1 | **0,601** | 0,197¹ |
| IoU samego znaku, font tylko ASCII | **0,554** | 0,168¹ |
| zła szerokość `ą` (na 98) | **3** | 81 |
| zła szerokość `Ą` / `Ę` | **4 / 3** | 68 / 71 |

¹ OgonekFix poszerza literę i przesuwa ją w prawo, więc „sam znak” zawiera u niego część
przesuniętej litery — porównanie całej litery jest dla niego sprawiedliwsze.

Zmiana od 20.11 (po naprawie detektora szeryfów i rekalibracji modeli) — liczby „przed” i „po”
zmierzone tym samym kodem na tym samym korpusie:

| | przed | po |
|---|---|---|
| IoU znaku, ASCII | 0,5531 | **0,5544** |
| IoU znaku, Latin-1 | 0,5995 | **0,6009** |
| IoU paścia, ASCII | 0,4852 | **0,4899** |
| litery poniżej 0,10 (ASCII, 1764 pomiarów) | 61 | **55** |
| **ogonki** poniżej 0,10 (392 pomiarów) | 34 | **25** |
| ogonki w paśmie | 0,357 | **0,379** |

Największy zysk to **mniej liter zepsutych**, nie wyższa średnia: ogonki w krojach pochylonych
szeryfowych (Nimbus Roman, C059, Z003, Bookman) mają w projektancie ogonek-hak wyrastający
z zawinięcia, a model pędzla rysował półksiężyc. Zasada doboru modelu (decyduje szeryfowość,
nie pochylenie) i naprawiony detektor szeryfów (16 szeryfowych krojów kursywnych było traktowanych
jak bezszeryfowe) obniżyły liczbę takich liter o 26%.

Transfer kreski z dawcy (`--zostaw-akcenty`: w foncie zostają `é`/`ć`/`ń`, `ó` i `Ó` trzeba
zbudować z innego dawcy): `ó` 0,791, `ń` 0,783, `ć` 0,752, `ź` 0,713, `ś` 0,736 — przenoszenie
kreski działa dobrze. **Wielkie `Ó` wypada wyraźnie gorzej (0,529)**: kreska nad wersalem
wymaga innego ustawienia niż nad minuskułą, a dawca `É` daje ją za nisko (−22 jednostki em
względem projektanta). To nowa luka, do naprawy.

Miara IoU została poprawiona: skia-pathops gubił pole w `union`, gdy operand miał wąski szew
zostawiony przez odjęcie znaku od litery (wynik rzędu jednostek zamiast pola znaku). Poprzednie
liczby w tym README były przez to zawyżone — niższe wartości teraz są uczciwe.

Słabsze miejsca (do dalszej pracy): kreska `ł` w krojach, w których projektant poszerza literę
(39 z 98 — FontPL trzyma szerokość `l`, bo tak robi większość), kreska rysowana z lustra grawisu
(`kreska lustro U+0060`), gdy font nie ma żadnego akentu, oraz kroje, w których projektant
narysował `ą` jako inną literę bazową (DejaVu Serif Italic, Noto Serif Italic) — to inna litera,
nie znak dodany, i modelu da się to zrobić tylko przypadkiem. Najlepszy wynik daje zawsze
bliźniak: pełna wersja tego samego kroju (`--blizniaki`) — wtedy litera jest dokładnie ta,
którą narysował projektant.

**Znane ograniczenie miary.** W 5 przypadkach na 1764 (wszystkie z kreską lustrowaną
z U+0060) `difference` w skia-pathops zwraca pole większe niż cała litera, więc wynik jest
fałszywie niski — np. `ó` w `Noto Serif Bold`: wektor 0,079, a raster (FreeType) 0,970, czyli
litera jest poprawna. Tych 5 wyników w raportach jest zaniżonych; `tools/raster_check.py`
pokazuje prawdziwy obraz.
