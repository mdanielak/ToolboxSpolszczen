# Audyt — stan danych i prac (MiniMax, 2026-11-20)

> Ocena tego audytu i nowa miara: [`AUDYT-CLAUDE-2026-11-21.md`](AUDYT-CLAUDE-2026-11-21.md).

Audyt wykonany na repozytorium `ToolboxSpolszczen` (gałąź `master`, HEAD `79a7176` w chwili
rozpoczęcia) oraz na powiązanym projekcie gry
`…/steamapps/common/Milki Delivery/MilkiDelivery_PolishTranslation` (HEAD `0686112`).

Narzędzia: `git`, `python3`/`FontPL/.venv` (`fonttools` 4.68, `skia-pathops`, `numpy`, `Pillow`),
`tools/benchmark.py`, `tools/calibrate.py`, `tools/show_cases.py`, analiza `Player.log`.
Wszystkie pomiary IoU podano w konwencji narzędzia: 1,0 = kontur identyczny z rysunkiem projektanta;
„sam znak” = to, co dorobione ponad literę bazową.

---

## 1. Co było przerwane

### 1.1 FontPL v2 — stan z 20.11 10:12–10:18 (ostatnia aktywność w repo)

W working tree było **11 zmodyfikowanych plików + 3 nieśledzone**, bez commita. Zakres pracy:

| Obszar | Stan zastany |
|---|---|
| Kursywa/oblique | rusztowanie gotowe (`is_italic`, `ITALIC_SLANT`, `OGONEK_ITALIC`, `STROKE_ITALIC`, `calibrate --style italic`), ale **modele to aliasy** — `OGONEK_ITALIC = OGONEK`, `STROKE_ITALIC = STROKE` |
| Kalibracja | komentarze z IoU modeli **usunięte** (było „sans: 26 krojów, IoU 0,621”, „serif: 25 krojów, IoU 0,389”), nowe wartości nieprzeliczone |
| Jakość składania | `drop_slivers`, `cap_stem` z 5 punktów, `DONOR_SHIFT_WEIGHT` + `measured_shift`, `_widen` dla `ł`, dawca ogonka tej samej wielkości |
| Atlasy | okienkowa transformata odległościowa pod SDF, filtr `_present()` (znak spoza fontu nie trafia do atlasu jako `.notdef`), auto-szerokość podglądu |
| Testy | 27 testów, wszystkie zielone — **ale testy nie obejmowały miary IoU** |

Dokumentacja (README, skill `fontpl-v2`) nie nadążała za kodem.

### 1.2 Milki Delivery — stan z 19.11

Projekt gry na `1.0.0-rc7`, commit czysty. `docs/POSTEP.md` i `docs/GRAFIKI_PLAN.md` opisują
przekazanie: przerobić 5 sprajtów UI → dodać `TextureReplacer.cs` → złożyć `rc8`.

W toolboxie pliki lekcji (`cases/milki-delivery.md`, `glossary/references/milki-delivery.md`)
istniały od 19.11 15:10, ale były **nieśledzone**, mimo że commit `79a7176` (20.11 09:30) dodał
do `cases/INDEX.md` wiersz i link w `engines/unity.md` — w HEAD wisiała referencja do pliku,
którego nie było. (Domknięte w commicie `846c5d5`.)

---

## 2. Błędy znalezione i naprawione

### 2.1 Miara IoU była zepsuta — to wyjaśnia „złe” liczby w README

Odjęcie znaku od litery bazowej (`difference(ą, a)`) zostawia wąski szew wzdłuż wspólnej
krawędzi. W `C059 Bold` to kontur o polu **26** przy wypełnieniu prostokąta obrysu **0,011**
(rozmiar 43,8 × 54,7). Skia-pathops liczy `union` takiego operandu rzędu **8,5** zamiast
**41 748** — pole praktycznie znika. Skutek: `iou()` zwracało **2024** zamiast **0,20**,
a agregat benchmarku „IoU znaku” wynosił **1,76** (wartość niemożliwa — IoU > 1).

Problem był **starszy niż WIP**: 41 z 98 krojów dawało wyniki > 1 już w HEAD. Powstał wtedy,
gdy `drop_slivers` zaczęło usuwać zdegenerowane kontury z gotowego glifu.

Naprawa: `geometry.drop_thin()` — odrzuca kontury znikome wobec największego konturu w ścieżce
(< 1% pola) **i** geometrycznie wąskie (wypełnienie < 0,1). Podwójny próg chroni prawdziwe
cienkie znaki: kreska `ł` w `Noto Serif Display Italic` ma wypełnienie 0,011, ale jest
największym konturem w swojej ścieżce, więc zostaje. Wywołanie w `iou()` czyści oba operandy.

### 2.2 Poszerzanie `ł` było regresją

`_widen()` poszerzało komórkę `ł`, gdy kreska wystawała w lewo. Pomiary:

- projektanci **poszerzają `ł` tylko w 39 krojach na 98** (w 59 `ł` ma dokładnie szerokość `l`),
- kreska `ł` **wystaje w lewo względem `l` w 71 krojach na 98** (mediana 31 jednostki) —
  to zamysł projektanta, nie błąd;
- poszerzanie przesuwało całą literę bazową: IoU `ł` **0,812 → 0,755**, zła szerokość **39 → 70**
  z 98 krojów.

Kod przywrócony do reguły „szerokość litery bazowej”; usunięto też `profile.monospace`, który
miał tylko tego jednego użytkownika.

### 2.3 Modele rysowane przeliczone dla 98 krojów

> **Nieaktualne.** Liczby z tej sekcji policzono skażoną miarą (skokowe `difference`,
> artefakt cache korpusu) - zob. sekcję 5.6 i [`AUDYT-CLAUDE-2026-11-21.md`](AUDYT-CLAUDE-2026-11-21.md).

`tools/calibrate.py` (scipy, Nelder-Mead, 400 iteracji × 2 rundy):

| Model | przed | po |
|---|---|---|
| ogonek — bezszeryfowe | 0,615 | 0,623 |
| **ogonek — szeryfowe** | 0,385 | **0,545** |
| **ogonek — pochyłe** | 0,452 | **0,534** |
| kreska `ł` — bezszeryfowa | 0,374 | 0,400 |
| kreska `ł` — szeryfowa | 0,415 | 0,424 |
| kreska `ł` — pochyła | 0,360 | 0,395 |

Efekt końcowy na scalonej literze (98 krojów, ogonki rysowane od zera):

| | przed | po |
|---|---|---|
| kursywa — mediana IoU znaku | 0,359 | **0,404** |
| kursywa — ogonki wyglądające źle (IoU < 0,10) | 36/188 (19%) | **24/188 (13%)** |
| kroje proste — mediana | 0,509 | 0,521 |

### 2.4 Przenoszenie pozycji kreski z dawcy — potwierdzone

`DONOR_SHIFT_WEIGHT = 0.5` (korekta ustawienia kreski oparte na pomiarze tego samego kroju)
jest niewidoczne w benchmarku ASCII: po strippingu nie ma żadnej litery z akcentem, więc
wszystkie donory to znaki samodzielne bez litery bazowej do pomiaru. W trybie Latin-1 `é`
przetrwa i korekta działa — wyniki są mieszane per litera, średnia rośnie:

| litera (Latin-1) | waga 0,0 | waga 0,5 |
|---|---|---|
| `ć` | 0,741 | **0,791** |
| `ń` | 0,682 | **0,732** |
| `ś` | 0,708 | **0,737** |
| `ź` | **0,772** | 0,721 |
| średnia | 0,692 | **0,708** |

W realnym scenariuszu (font ma `é`, brakuje `ó` — typowy przypadek gry):

| | `ó` mediana IoU znaku | p25 |
|---|---|---|
| waga 0,0 | 0,674 | 0,492 |
| **waga 0,5** | **0,791** | **0,678** |

Uzasadnienie statystyczne: korelacja odchyleń ustawienia kreski między literami w 98 krojach
0,5–0,7 (`o`↔`e` 0,71, `o`↔`a` 0,55, `e`↔`u` 0,47), więc przenoszenie odchylenia dawcy ma podstawę.

---

## 3. Milki Delivery — ustalenia

### 3.1 Test runtime dotyczy starszej wersji niż obecne wydanie

`Player.log` z 19.11 19:33 pokazuje uruchomienie gry z BepInEx 5.4.23.5 i pluginem
„Milki Delivery PL 1.0.0”: `Loaded 2313 PL translations. Harmony patches applied.` — bez błędów.
Ale:

| Czas | Zdarzenie |
|---|---|
| 19:29 | paczka `rc5` (2313 wpisów) |
| **19:33** | **uruchomienie gry** — log, `rc5` |
| 19:39 | paczka `rc6` |
| 19:45 | paczka `rc7` (2673 wpisy) |
| 21:41 | commit projektu `rc7` |

**`rc6` i `rc7` nigdy nie uruchomiono w grze.** W katalogu gry leży najnowszy plugin
(bajt w bajt identyczny z `work/plugin_out/`, MD5 `bae5d63c6d395f55352cf95bff70e9ec`,
2673 wpisy) — czyli gra jest „zainstalowana" na `rc7`, ale ten build nie był przetestowany.
Adnotacja „runtime NIEPOTWIERDZONE” w `docs/REVIEW.md` i wiersz w `cases/INDEX.md` są więc
**nadal prawdziwe** — tylko powód jest inny, niż sugerowała kolejność commitów.

### 3.2 Lekcja w toolboxie opisuje starszy stan projektu

`cases/milki-delivery.md` mówi o `1.0.0-rc1` i 2392 wpisach; projekt jest na `rc7` z 2673
wpisami w `pl.tsv`. Glosariusz w toolboxie jest kopią `translation/glossary.md` — aktualny ✓.

### 3.3 Fonty PL — sprawdzone

Oba zainstalowane fonty mają komplet 18/18 liter PL (`Itim-Regular_PL.ttf` 980 glifów,
`Pedagogique-Bold_PL.otf` 223 glify, oba UPM 1000). `tools/fonts/src/` (oryginały) jest
**nieśledzone i nieobjęte `.gitignore`**; obok `Pedagogique Bold.otf` nie ma pliku licencji
(`Itim-OFL.txt` jest).

### 3.4 Narzędzie do przeniesienia do toolboxa

`tools/extract_texts.py` w projekcie Milki to statyczny parser metadanych CLI z
`Assembly-CSharp.dll` (bez `Assembly.Load`) + dekoder `MonoBehaviour` — powstał dlatego, że
`data.unity3d` tego Unity 6 nie ma zapisanego typetree (`read_typetree()` rzuca 27 404
błędy). Rozwiązanie jest uniwersalne dla gier Unity bez typetree i powinno żyć w toolboxie.

---

## 4. Propozycje dalszych poprawek

### FontPL — narzędzia pomiarowe

1. ~~**Raport benchmarku w podziale na style**~~ — **zrobione w tym samym commicie**:
   `tools/benchmark.py` kończy się podziałem bezszeryfowe / szeryfowe / pochyłe wraz
   z odsetkiem wyników poniżej 0,10. Bez podziału nie widać, że jakość rysowanych znaków
   zależy od stylu: dla samych ogonków mediana wynosi 0,55 (bezszeryfowe), 0,37 (szeryfowe),
   0,40 (pochyłe), a dla wszystkich 18 liter 0,63 / 0,57 / 0,56.
2. **Tryb benchmarku, który zachowuje akcenty** (`--zostaw-akcenty`): wtedy widać korektę
   ustawienia kreski z dawcy, której ASCII nie mierzy wcale (w Latin-1 `ć` 0,741 → 0,791,
   `ń` 0,682 → 0,732, `ś` 0,708 → 0,737, ale `ź` 0,772 → 0,721).
3. **Miara rastrowa jako kontrola.** Wektorowy IoU zależy od skia-pathops; równoległa miara
   na rastrze (Pillow/FreeType, ta sama maska) dałaby niezależny cross-check. Warto, bo wykryto
   nią całą regresję 2.1.
4. **`show_cases.py` powinien brać przypadki z benchmarku**, nie tylko pary `krój:znaki`
   wpisywane ręcznie — dziś trzeba znać nazwy krojów, żeby zobaczyć najgorsze przypadki.

### FontPL — jakość znaków

5. **Ogonek w kursywie**: 13% krojów pochyłych nadal poniżej IoU 0,10. Prosta kreska pochylona
   nie oddaje ogonka wyrastającego z zawinięcia — potrzebny osobny kształt (hak), nie model
   pędzla. To największa z wykrytych luk jakościowych.
6. **Kreska `ł`** to najsłabszy element (IoU 0,36–0,46). Rysowana jest prostym równoległobokiem,
   a projektanci często rysują ją lekko zakrzywioną — model może dostać osobny parametr krzywizny.
7. **Opcja `--poszerz-l`** dla 39 krojów, w których projektant poszerza `ł`: dziś FontPL trzyma
   szerokość `l` (zgodnie z większością), ale można dać opcję zgodną z tymi 39.
8. **CI**: 29 testów, brak `ruff` w środowisku i brak uruchomienia w GitHub Actions — regresje
   metry przeszłyby niezauważone.

### Milki Delivery

9. **Uruchomić `rc7` w grze** (10 minut) — paczka jest już zainstalowana, nieprzetestowana.
10. **Uzupełnić `cases/milki-delivery.md`** o stan `rc7` (2673 wpisy, test runtime na `rc5`)
    i poprawić wiersz w `cases/INDEX.md` („runtime niepotw. — test wykonano na `rc5`”).
11. **`tools/fonts/src/`**: dodać do `.gitignore` albo do commitu wraz z licencją
    `Pedagogique Bold.otf`.
12. **Awans `tools/extract_texts.py`** (statyczny parser metadanych DLL) do toolboxa jako
    narzędzie do gier Unity bez typetree.

### Proces

13. **Skrypt kalibracyjny jest wolny** (~30 min na model na 4 rdzeniach) — cache korpusu
    (subset fontów raz) skróciłoby to do minut.
14. **`docs/POSTEP.md` tylko w projekcie gry**: przy pracy nad toolboxem brakuje odpowiednika,
    który mówiłby, co było w trakcie — dlatego stan WIP z 20.11 musiał być odtwarzany z diffu
    i mtimes.

## 5. Wdrożone poprawki (propozycje 1–4 i 12)

Wszystkie cztery propozycje pomiarowe i przyspieszenie kalibracji zostały wdrożone.
Poniżej wyniki — liczby są zmierzone, nie oszacowane.
Szczegółowy dziennik wdrożenia (plik po pliku, komendy, decyzje, ślepe zaułki):
[`AUDYT-MINIMAX-2026-11-21.md`](AUDYT-MINIMAX-2026-11-21.md).

### 5.1 Wspólna logika pomiaru (`fontpl/measure.py`)

Benchmark, podgląd przypadków i kontrola rastrowa korzystają teraz z **jednego** miejsca
(`fontpl/measure.py`), więc ich liczby opisują dokładnie to samo. Wcześniej `show_cases.py`
importował z `benchmark.py`, a każde narzędzie liczyło po swojemu.

### 5.2 Tryb `--zostaw-akcenty` (propozycja 1)

Latin-1 **bez** `ó`/`Ó`: wszystkie inne akcenty zostają w foncie jako dawcy, a `ó` musi
zostać zbudowane z innego dawcy kreski (np. z `é`). Bez tego trybu korekta ustawienia kreski
z dawcy była w benchmarku niewidoczna — `ó` po prostu było już w foncie i nie było odbudowywane.

Pomiar na pełnym korpusie (98 krojów, 980 pomiarów): mediana IoU znaku `ó` **0,791**, `ń` 0,783,
`ć` 0,752, `ź` 0,713, `ś` 0,736 — przenoszenie kreski z dawcy działa dobrze. Wyraźnie gorzej
wypada wielkie `Ó`: mediana **0,529** (p10: 0,300). To nowa, nieudokumentowana wcześniej luka:
kreska nad wersalem wymaga innego ustawienia niż nad minuskułą, a dawca `É` daje ją „za nisko” —
mierzone **22 jednostki em** za nisko względem projektanta.

Średnie w tym trybie: IoU litery 0,9585, IoU znaku 0,6874, IoU paścia 0,6460. Podział na style
(IoU znaku): bezszeryfowy 0,750 (5/260 poniżej 0,10), szeryfowy 0,696 (4/250), pochyły 0,726
(2/470) — czyli przy przenoszeniu kreski z dawcy wszystkie style wychodzą podobnie.

### 5.3 Miara rastrowa jako niezależna kontrola (propozycja 2)

`fontpl/raster.py` rasteryzuje glify przez FreeType (Pillow) i porównuje maski bitowe —
bez geometrii boolowskiej, na której stoi miara wektorowa. `tools/raster_check.py` liczy obie
miary dla tego samego zestawu liter i porównuje je.

Wynik na pełnym korpusie (98 krojów, 1764 pomiary, 96 px/em): korelacja rangowa (Spearman)
**+0,920**, średnia różnica `raster − wektor` = **−0,045**, średnia różnica bezwzględna 0,061.
Raster jest minimalnie pesymistyczny — cienka kreska przy 96 px/em bywa cieńsza niż piksel.

Kontrola zadziałała **dwa razy**:

1. **Wyłapała błąd w samej sobie.** Pierwsza wersja rysowała glif od „pióra” w ramce 4×size,
   ale kotwica Pillowa (`la`) trzymała linię bazową przy dole ramki — ogonek i wszystko poniżej
   linii bazowej wypadało poza obraz. `ą` renderowało się wtedy **piksel w piksel jak `a`**
   (1448 px dla obu), a maska znaku była pusta. Po kotwiczeniu do linii bazowej (`anchor="ls"`)
   i przesunięciu pióra w środek ramki mask jest kompletna.
2. **Wyłapała błąd w mierze wektorowej.** W 5 przypadkach na 1764 `difference` w skia-pathops
   zwraca pole **większe** niż cała litera (np. 261 118 przy polu litery 184 888), więc znak
   wygląda, jakby go w ogóle nie odjęto. Wszystkie 5 dotyczą kreski lustrowanej z U+0060
   (`DejaVu Sans Book`, `DejaVu Serif Book`, `DejaVu Serif Condensed`, `Noto Serif Bold`,
   `Noto Serif Display Bold`). Przykład: `ó` w `Noto Serif Bold` — wektor **0,079**, raster
   **0,970**. Litera jest w rzeczywistości dobra (tak wynika z rasteryzacji gotowego fontu),
   to operacja boolowska kłamie. **Znane ograniczenie**: 5 wyników w raportach jest fałszywie
   niskich; miara rastrowa pokazuje prawdziwy obraz.

Wniosek: miara wektorowa nie kłamie w rankingu (korelacja +0,92 na pełnym korpusie), ale
w pojedynczych przypadkach potrafi zwrócić wynik niższy od prawdziwego — dlatego warto mieć
niezależną kontrolę i znać jej granice.

### 5.4 `show_cases.py --worst N` (propozycja 3)

Narzędzie bierze teraz N najgorszych przypadków z benchmarku (najniższe IoU znaku) zamiast
ręcznie wpisywanych par `krój:znaki`. Wcześniej trzeba było znać nazwy krojów, żeby w ogóle
zobaczyć najgorsze przypadki.

### 5.5 Ogonek w kursywie (propozycja 4) — najważniejsze ustalenie

Zamiast zgadywać kształt haka, zmierzono, co się dzieje. Wyniki zmieniły podejście:

1. **Kształt modelu jest wystarczający.** Dopasowując parametry osobno dla każdego kroju,
   osiągamy IoU **0,69–0,92** — także dla tych krojów, gdzie wspólny model dawał 0,005–0,47.
   To nie brak parametrów, tylko **zbyt wiele krojów na jeden model**.
2. **Pochylenie nie było przyczyną.** Model narysowany prosto i porównany z ogonkiem
   odwróconym z pochylenia daje dokładnie ten sam wynik (mediana 0,498 w obu). Rysowanie
   kursywy bez pochylenia wyników nie poprawia.
3. **Ogonki dzielą się na dwie grupy.** Jedne to „hak wystający w prawo” (Nimbus Roman,
   C059, Z003, Bookman): prawdziwy ogonek sięga 105–212 jednostek w prawo od nasady
   (nasz model: 32–58), a my idziemy w dół o 20–40 jednostek za głęboko. Drugie to kroje,
   w których projektant narysował `ą` jako inną literę bazową (DejaVu Serif Italic, Noto Serif
   Italic): ogonek sięga 393–437 jednostek w dół i nie ma prawa krawędzi — modelu da się to
   zrobić, ale to inna litera, nie znak dodany.
4. **Reguła „koniec ogonka = prawa krawędź litery bazowej”** trafia dokładnie w kroje
   z hakiem (C059 Italic: 155 = 155; Bookman Demi Italic: 168 ≈ 171), ale nie w pozostałe.
   Sama w sobie nie wystarcza.
5. **Korelacja z pochyleniem kroju** (najlepszy `tip_x` na krój vs pochylenie) wynosi
   +0,517 — sygnał istnieje, ale adaptacja według niego daje ledwie +0,01 mediany.

**Wniosek i wdrożenie:** hak jako osobny obrys (własna oś, własny profil grubości) został
zaimplementowany i zweryfikowany — ale **nie włącza się go w modelu**, bo nie poprawia wyniku.
Zamiast tego naprawiono dwie rzeczy, które naprawdę psuły wynik:

* **detektor szeryfów** (`profile.serif`) był zepsuty: pętla po `n`/`H` zwracała wynik już po
  pierwszym znaku, więc `H` nigdy nie był sprawdzany, a w kursywie (skośny szeryf) poziomy
  przekrój nie łapie szerokości szeryfu. W efekcie **16 szeryfowych krojów kursywnych było
  traktowanych jak bezszeryfowe** (Noto Serif Italic, Liberation Serif Italic, FreeSerif
  Italic…). Po poprawce (stopa litery `T`, mierzona na kilku wysokościach) wszystkie 98 krojów
  jest klasyfikowanych poprawnie: 50 szeryfowych, 48 bezszeryfowych.
* **dobór modelu**: model kursywny był dawany każdemu fontowi z pochyleniem — także
  pochylonemu bezszeryfowemu (oblique), który powinien dostać model bezszeryfowy.
  Po zmianie (decyduje szeryfowość, pochylenie tylko przechyla) liczba ogonków poniżej
  IoU 0,10 spadła **z 34 do 25 na 392 pomiarach**, a średni IoU znaku wzrósł z 0,4835 na
  0,4906, a IoU w paście z 0,3566 na 0,3787. Mediana ogonków przy tym **spadła** z 0,557 na
  0,543 — zysk jest w ogonkach skrajnie zepsutych, nie w przeciętnych.

### 5.6 Kalibracja: cache, wczesne zatrzymanie i wiarygodny cel (propozycja 12)

* **Cache listy fontów wzorcowych** (`FontPL/.cache/corpus-<sha1>.json`): skan katalogu
  systemowego trwał ~10 s, teraz jest zapamiętywany i walidowany po mtime/rozmiarze plików.
* **Wczesne zatrzymanie** (`--patience`, domyślnie 150 wywołań bez poprawy): Nelder-Mead po
  plateau wędrował setki wywołań. Runda kończy się, gdy strata przestaje się poprawiać.
* **`--strata mean|trimmed|median`**: do wyboru, co jest minimalizowane.
* **`ProcessPoolExecutor` zamiast `multiprocessing.Pool`**: gdy inicjalizacja workera się
  wywalała, `Pool` respawnował go w nieskończoność, a rodzic wisiał do timeoutu (10 min
  bez wyniku). `ProcessPoolExecutor` od razu mówi o błędzie.
* Pomiar czasu (pełna kalibracja sześciu modeli, 3 wiązki × ogonek i `ł`, 60 krojów na
  iterację): ogonek sans 270 s, kreska sans 19 s, ogonek szeryfowy 136 s, kreska szeryfowa 14 s,
  ogonek kursywny 164 s, kreska kursywna 18 s — **łącznie ~10,4 min** zamiast ~30 min na sam
  model. Kreska `ł` jest 10× tańsza niż ogonek, bo ma mniej parametrów.

**Najważniejsze odkrycie tej rundy — cel kalibracji był skażony.** Miara „znak = litera
minus litera bazowa” jest **skokowa**: gdy narysowany ogonek wchodzi na literę, znika z niego
cały kawałek. Dwa praktycznie identyczne modele (IoU między nimi 0,991, ramka różni się
o 0,6 jednostki) dawały odpowiednio **0,344 i 0,453** średniej — skok o 0,11 przy zmianie
jednego parametru o 0,004. Kalibracja goniła więc artefakt pomiaru, nie jakość.

Wprowadzono miarę **w paście** (`fontpl/measure.py:band_iou`): oba kształty przycinane do
pionowego zakresu prawdziwego znaku, bez odejmowania czegokolwiek. Ta sama zmiana parametru
daje teraz 0,3288 → 0,3294 zamiast skoku 0,11. Wyniki kalibracji sprzed tej poprawki
(dla porównania w audycie) nie były wiarygodne — dlatego modele przeliczono od nowa.


### 5.7 Cache korpusu: pułapka stanu fontu

Cache listy fontów wzorcowych działa (98 krojów w 3,8 s zamiast ~10 s skanu), ale **nie
wystarczy zapamiętać ścieżki plików**. Font otwarty ponownie z cache ma inne kontury niż ten
sam font odczytany podczas skanu: skan wywołuje `report()`, a ten rozładowuje tabelę `glyf`.
Różnica jednego punktu wystarczyła, żeby suma konturów (litera bazowa + znak) zostawiła
skrzepkę na styku — a wtedy `union` w skia-pathops **gubi pole** i IoU wychodzi większe
od 1 (w jednym przypadku 9,3 zamiast 0,90).

Objawy były podstępne: benchmark z cache pokazywał lepsze wyniki (IoU znaku 0,5799 vs 0,5531
z HEAD), co wyglądało na poprawę. Porównanie krok po kroku (ten sam kod, te same fonty,
różnica tylko w sposobie otwarcia pliku) wykazało, że „lepszy" wynik był artefaktem.

Poprawka: `corpus.usable()` — przy otwieraniu fontu z cache sprawdzamy go tak samo jak przy
skanie (`has_real`), więc wraca do stanu sprzed skanu. Dodano dwa testy regresyjne:
kształt glifu nie może zależeć od stanu fontu, a zbudowana litera nie może zawierać
fragmentów litery bazowej. **Modele przeliczono od nowa na poprawionym korpusie** — te
z poprzedniej rundy miały cele skażone tym samym artefaktem.

Wniosek ogólny: każda optymalizacja mierzy to, co jej podano. Miara, która potrafi
wygenerować wynik większy od 1, nie nadaje się do kalibracji — a zmiana w kodzie
pomiarowym potrafi wyglądać jak poprawa jakości.
