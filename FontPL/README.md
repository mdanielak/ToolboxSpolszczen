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
   krojów bezszeryfowych, szeryfowych i pochyłych), kreska i kropka — z grubości laski kroju.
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
pole wychodzi rzędu jednostek zamiast pola znaku, a IoU skacze powyżej 1. `tools/show_cases.py`
rysuje wybrane kroje obok siebie — czerwony to rysunek projektanta, czarny to wynik FontPL
(`python tools/show_cases.py out.png "Nimbus Roman Italic:ĄĘ" --mode ascii`).

## Granice

* fonty zmienne (`fvar`, CFF2) — najpierw zrób instancję statyczną,
* font z 65 535 glifami nie przyjmie nowych,
* nowe glify nie mają hintingu; tabele `hdmx`/`LTSH`/`DSIG` są usuwane (opcjonalne, nieaktualne po zmianie),
* FontPL nie zapisuje zasobów silnika (bundle Unity, paki Unreal) — daje font i glify do atlasów.

## Dla deweloperów

```
fontpl/        pakiet: polish (litery), profile (pomiary kroju), donors (znaki z fontu),
               synth (modele rysowane), compose (składanie), writer (zapis tabel), fix (całość),
               inspect (diagnoza), corpus (wyszukiwanie fontów), render (podgląd, glify, SDF), cli
tools/         benchmark.py, calibrate.py (scipy), measure_anchors.py, debugdraw.py,
               show_cases.py (podgląd „projektant vs FontPL”)
tests/         python -m unittest discover -s tests
```

Pomysły podpatrzone w OgonekFix (bez kodu): cedylla ≠ ogonek, wykrywanie atrap, scalanie konturów,
lustro grawisu jako kreska, pełna wersja kroju z systemu jako źródło.

## Wyniki

98 krojów z systemu (DejaVu, Liberation, Noto, URW/GhostScript, FreeFont), polskie litery usunięte
i odbudowane. IoU: 1,0 = kontur identyczny z narysowanym przez projektanta. „Sam znak” to tylko to,
co dorobione ponad literę bazową — miara surowa: przesunięcie kreski o 2% em obniża ją wyraźnie.

| | FontPL | OgonekFix |
|---|---|---|
| IoU całej litery, font Latin-1 | **0,929** | 0,851 |
| IoU samego znaku, font Latin-1 | **0,600** | 0,197¹ |
| IoU samego znaku, font tylko ASCII | **0,553** | 0,168¹ |
| zła szerokość `ą` (na 98) | **3** | 81 |
| zła szerokość `Ą` / `Ę` | **4 / 3** | 68 / 71 |

¹ OgonekFix poszerza literę i przesuwa ją w prawo, więc „sam znak” zawiera u niego część
przesuniętej litery — porównanie całej litery jest dla niego sprawiedliwsze.

Miara IoU została poprawiona: skia-pathops gubił pole w `union`, gdy operand miał wąski szew
zostawiony przez odjęcie znaku od litery (wynik rzędu jednostek zamiast pola znaku). Poprzednie
liczby w tym README były przez to zawyżone — niższe wartości teraz są uczciwe, a jakość
jest lepsza: kursywa w ogonkach poprawiła się z 0,36 na 0,40 mediany.

Mediany IoU samego znaku (Latin-1): kreski z fontu 0,66–0,79, kropki 0,70–0,73, rysowane ogonki
0,54–0,57 (bezszeryfowe 0,55, szeryfowe 0,37, pochyłe 0,40), rysowane `ł` 0,36, `Ł` 0,46.

Słabsze miejsca (do dalszej pracy): ogonki w krojach szeryfowych i kursywach (cienki, włosowy
ogon trudno oddać modelem pędzla; w kursywie ogonek dodatkowo wyrasta z zawinięcia) — w 13%
krojów pochyłych ogonek wychodzi poza akceptowalne (IoU < 0,10; przed kalibracją 19%),
kreska `ł` w krojach, w których projektant poszerza literę (39 z 98 — FontPL trzyma szerokość
`l`, bo tak robi większość), kreska rysowana z lustra grawisu (`kreska lustro U+0060`), gdy font
nie ma żadnego akentu. Najlepszy wynik daje zawsze bliźniak: pełna wersja tego samego kroju
(`--blizniaki`) — wtedy litera jest dokładnie ta, którą narysował projektant.
