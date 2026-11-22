# Audyt wdrożenia — FontPL, 2026-11-21 (propozycje 1–4 i 12)

> Ocena tego audytu, poprawiona miara i nowe wyniki: [`AUDYT-CLAUDE-2026-11-21.md`](AUDYT-CLAUDE-2026-11-21.md).
> Numeracja „propozycji” w tym dokumencie jest przesunięta o jeden względem listy w
> `AUDYT-MINIMAX-2026-11-20.md` (tu „1” = tam 2, tu „12” = tam 13).

Dokument opisuje **dokładnie co zostało zrobione** w rundzie z 21.11.2026: plik po pliku,
symbol po symbolu, z komendami, liczbami, decyzjami i ślepymi zaułkami. Nie jest to podsumowanie
wyników (to jest w [`AUDYT-MINIMAX-2026-11-20.md`](AUDYT-MINIMAX-2026-11-20.md), sekcja 5) — tu jest dziennik
pracy: co, dlaczego, jak i czym to zmierzono.

Poprzedni audyt (`AUDYT-MINIMAX-2026-11-20.md`, 2026-11-20) ustalił stan wyjściowy i zaproponował
poprawki. Ta runda wdrożyła propozycje **1, 2, 3, 4 i 12** oraz poprawiła w poprzednim
audycie liczby, które okazały się nieaktualne (sekcja 5.2, 5.3, 5.5, 5.6).

---

## 1. Zlecenie, stan repo i wynik

Zlecenie: wdrożyć **propozycje 1, 2, 3, 4 i 12** z audytu, zaktualizować dokumentację,
przepuścić testy, zrobić commit i push.

| | przed | po |
|---|---|---|
| HEAD | `6db94d1` | `481571f` |
| gałąź / remote | `master` → `origin` (`mdanielak/ToolboxSpolszczen`) | bez zmian |
| testy | 29 | **41** (wszystkie zielone) |
| pliki | — | 11 zmodyfikowanych + 3 nowe |
| commity | — | 5 tematycznych |

Pliki objęte zmianą:

* **nowe** — `FontPL/fontpl/measure.py`, `FontPL/fontpl/raster.py`, `FontPL/tools/raster_check.py`
* **zmienione** — `.gitignore`, `FontPL/README.md`, `FontPL/fontpl/{corpus,geometry,profile,synth}.py`,
  `FontPL/tests/test_fontpl.py`, `FontPL/tools/{benchmark,calibrate,show_cases}.py`,
  `docs/AUDYT-MINIMAX-2026-11-20.md`

Środowisko: `FontPL/.venv` (fonttools 4.68, skia-pathops, numpy, Pillow 12.3, scipy 1.18),
4 rdzenie, korpus referencyjny = 98 krojów z systemu (DejaVu, Liberation, Noto, URW/GhostScript,
FreeFont).

Konwencja liczb: IoU 1,0 = kontur identyczny z rysunkiem projektanta; „znak” = to, co dorobione
ponad literę bazową; „paście” = ta sama miara w pionowym paśmie, w którym znak leży.

---

## 2. Co wdrożono (mapa na szczegóły)

| propozycja | co powstało | szczegóły |
|---|---|---|
| **1** — benchmark zachowujący akcenty | `tools/benchmark.py --zostaw-akcenty` | 3.8, 5.4 |
| **2** — miara rastrowa | `fontpl/raster.py`, `tools/raster_check.py` | 3.2, 3.7, 5.4 |
| **3** — `show_cases.py --worst N` | `tools/show_cases.py` | 3.6, 5.4 |
| **4** — ogonek w kursywie | `fontpl/profile.py`, `fontpl/synth.py` | 3.4, 3.5, 7 |
| **12** — kalibracja z cache i wczesnym zatrzymaniem | `fontpl/corpus.py`, `tools/calibrate.py` | 3.8, 3.9, 6 |

Wspólny fundament: **jedno miejsce liczenia pomiarów** (`fontpl/measure.py`) i **gładka miara
w paście** jako cel optymalizacji — bo miara „znak = litera − litera bazowa” jest skokowa
(dwa niemal identyczne modele dawały 0,344 i 0,453; ta sama zmiana parametru skacze o 0,11).

---

## 3. Zmiany plik po pliku

### 3.1 `fontpl/measure.py` (nowy) — wspólna logika pomiaru

Jedno miejsce, w którym liczy się „co FontPL zrobił z literą wobec oryginału”. Wcześniej
`show_cases.py` importował z `benchmark.py`, a kontrola rastrowa musiałaby duplikować pomiar
jeszcze raz — trzy narzędzia, trzy definicje tej samej wielkości.

| symbol | co robi |
|---|---|
| `RANGES` | `ascii` = 0x20–0x7E, `latin1` = 0x20–0xFF |
| `ACUTE_FROM_DONOR` | `"óÓ"` — w trybie `--zostaw-akcenty` te dwa znaki trzeba zbudować z innego dawcy |
| `subset_codes(mode, keep_accents)` | kody znaków zostające w obciętej kopii fontu |
| `stripped(font, mode, keep_accents)` | kopia fontu zcięta do wybranych znaków (brak polskich liter do odbudowy) |
| `Case` | jeden przypadek: znak, litera bazowa, styl, metoda, źródło, `iou_letter`, `iou_mark`, `iou_band`, `dx/dy`, stosunki szerokości/wysokości, `advance_ok`, opcjonalnie ścieżki |
| `style_of(profile)` | podział na bezszeryfowy / szeryfowy / pochyły — ten sam, co w raporcie benchmarku |
| `band_iou(drawn, real_mark)` | **gładka miara**: oba kształty przycięte do pionowego zakresu prawdziwego znaku (margines 5% wysokości), porównane bez odejmowania czegokolwiek |
| `measure(ref, mode, chars, keep_accents, keep_paths)` | obudowa → pomiar → lista `Case`; zwraca (font po odbudowie, przypadki) |

### 3.2 `fontpl/raster.py` (nowy) — miara rastrowa

| symbol | co robi |
|---|---|
| `font_bytes(font)` | font zapisany do `BytesIO` (FreeType czyta z pamięci) |
| `render_mask(data, char, size)` | maska bitowa glifu w stałej ramce 4×size; glif **kotwiczony do linii bazowej** (`anchor="ls"`), pióro w środku ramki |
| `mark_mask(data, char, base, size, base_mask)` | maska znaku = maska litera − maska litery bazowej; `base_mask` pozwala odjąć bazę **z innego fontu** — tak robi miara wektorowa, więc obie miary porównują to samo |
| `raster_iou(a, b)` | IoU dwóch masek bitowych |

### 3.3 `fontpl/geometry.py`

* `iou()` rozdzielone na `iou()` (oczyszcza oba operandy przez `drop_thin`) i `iou_prepared()`
  (operandy już oczyszczone). W kalibracji operand z projektanta jest stały przez tysiące
  wywołań — oczyszczenie raz, potem tylko ta funkcja.
* `drop_thin()`: `list(path.contours)` i **wczesny powrót dla ≤ 1 konturu** — jeden kontur nie ma
  z czym się porównywać, a pętla na pustej ścieżce kosztowała czas w kalibracji.

### 3.4 `fontpl/profile.py` — naprawiony detektor szeryfów

Stary kod:

```python
for char in "nH":
    ...
    if foot:
        return (foot[0][1] - foot[0][0]) > 1.6 * stem
```

Pętla zwracała wynik już po `n`, więc **`H` nigdy nie był sprawdzany**. Dodatkowo poziomy
przekrój nie łapie szerokości skośnego szeryfu w kursywie.

Nowy kod: `for char in ("T", "n")`, a dla każdej litery:

1. `mid = _span_width(path, box, 0.5)` — szerokość tuszu w połowie wysokości litery (to laska),
2. dla `frac in (0.02, 0.06)`: `foot = _span_width(path, box, frac)` — stopa u dołu,
3. `return True`, gdy `foot > 1.5 * mid`.

Pomiar: **50 szeryfowych / 48 bezszeryfowych**, zero błędów; **16 szeryfowych krojów kursywnych
przestało być traktowanych jak bezszeryfowe** (Noto Serif Italic, Liberation Serif Italic,
FreeSerif Italic…).

### 3.5 `fontpl/synth.py` — modele

* `ogonek_model()` / `stroke_model()`: **decyduje szeryfowość, pochylenie tylko przechyla**.
  Pochylony bezszeryfowy (oblique) dostaje model bezszeryfowy; osobny model dostaje pochylony
  szeryfowy (kursywa typograficzna).
* `OgonekModel`: nowe pola `hook_len`, `hook_rise`, `hook_bow`, `hook_thick`, `hook_tip`
  (domyślnie 0 = hak wyłączony) + właściwość `has_hook`.
* `hook_axis()`: osobna oś haka — od kolana ogonka do czubka w prawo, z własnym profilem
  grubości; hak rysowany **obok** osi ogonka, więc włączenie go nie przebudowuje całego kształtu.
* 6 modeli przeliczonych od zera na poprawionym korpusie (wartości w sekcji 6).

### 3.6 `tools/benchmark.py` — przepisany na `measure.py`

Nowe opcje: `--zostaw-akcenty` (propozycja 1), `--zapisz-json`, `--chars`, `--style`, `--limit`.
Raportuje **trzy miary** (litery, znak, paście) i **podział na style** z liczbą wyników
poniżej 0,10. Stare liczby pozostają porównywalne — to ta sama definicja „znaku”, tylko
z dodatkową miarą obok.

### 3.7 `tools/raster_check.py` (nowy) — niezależna kontrola miary

Dla każdego kroju liczy obie miary na tych samych literach i porównuje. Korelacja rangowa
(Spearman) liczona **własnym kodem**, bez zależności od scipy (`spearman()` — rangi ze średnią
dla remisów, Pearson na rangach). Wypisuje: tabelę per znak (mediana wektor vs raster),
średnią różnicę, średnią różnicę bezwzględną oraz 12 największych rozjazdów.

### 3.8 `tools/show_cases.py` — `--worst N`

Bierze N najgorszych przypadków **z benchmarku** (najniższe IoU znaku) zamiast ręcznie
wpisywanych par `Krój Styl:znaki` — wcześniej trzeba było znać nazwy krojów, żeby w ogóle
zobaczyć najgorsze przypadki. Stary tryb ręcznych par działa dalej. Nowe opcje: `--chars`,
`--style`, `--limit`.

### 3.9 `fontpl/corpus.py` — cache listy fontów wzorcowych

* `_cache_key(dirs, chars, upright_only)` → sha1; `_cached_paths()` sprawdza **mtime i rozmiar**
  każdego pliku (niezmieniony plik = trafienie cache), `_save_cache()` zapisuje listę.
* `_scan_reference_paths()` — skan połączony z otwieraniem fontów, żeby cache trzymało ścieżki
  tych samych plików, które faktycznie przeszły test.
* `usable()` — przy otwieraniu fontu z cache **przywraca stan sprzed skanu** (`has_real` →
  `report()`, który rozładowuje tabelę `glyf`). Bez tego font z cache miał inne kontury niż ten
  sam font odczytany podczas skanu: różnica jednego punktu zostawiała skrzepkę na styku, `union`
  w skia-pathops gubił pole i IoU wychodziło **9,3 zamiast 0,90**. Wprowadzenie cache
  wyglądało wtedy jak poprawa jakości (IoU znaku 0,5799 vs 0,5531 z HEAD) — porównanie krok po
  kroku wykazało, że to artefakt.

### 3.10 `tools/calibrate.py` — propozycja 12

| zmiana | po co |
|---|---|
| `--strata mean\|trimmed\|median` | opcja **nie istniała** — `args.strata` wywalało loss przy każdym wywołaniu |
| `--patience` (domyślnie 150) | Nelder-Mead po plateau wędrował setki wywołań; runda kończy się, gdy strata przestaje się poprawiać (`_Stopper` rzuca `StopIteration` w callbacku — scipy 1.18 obsługuje to bez szkód) |
| `ProcessPoolExecutor` zamiast `multiprocessing.Pool` | `Pool` przy błędzie inicjalizacji respawnował worker **w nieskończoność**, a rodzic wisiał do timeoutu (10 min bez wyniku); `ProcessPoolExecutor` od razu mówi o błędzie |
| cel = `band_iou` zamiast `iou(difference(...))` | miara skokowa goniła szum zamiast jakości |
| `skip_fields()` | pola haka poza optymalizacją (patrz 7) |
| `_style_of()` | nowe wiązki: sans = wszyscy bezszeryfowi **włącznie z oblique**, serif = szeryfowe proste, italic = szeryfowe pochylone |
| `g.drop_thin(real)` raz na próbkę | operand z projektanta jest stały — oczyszczamy go raz, nie przy każdym wywołaniu straty |

### 3.11 `tests/test_fontpl.py` — 29 → 41 testów

| klasa | co pilnuje |
|---|---|
| `ModelSelectionTests` | model dobierany wg szeryfowości, a nie pochylenia |
| `RasterAndMeasureTests` | miara rastrowa widzi sam znak, zgadza się z wektorową; **ramka nie ucina ogonka** |
| `BandMeasureTests` | miara w paście jest ciągła wobec parametrów modelu |
| `SeamTests` | brak skrzepek w zbudowanej literze; kształt nie zależy od stanu fontu (regresja na cache) |

Test ramki ma zęby: przy starej ramce (kotwica `la`) **pada** — sprawdzone osobno, nie tylko
„przechodzi na nowym kodzie”.

### 3.12 `.gitignore`

`/FontPL/.cache/` — cache listy fontów to runtime, nie commitujemy go.

---

## 4. Polecenia

```sh
cd FontPL

# testy
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests

# benchmarki
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/benchmark.py \
    /usr/share/fonts /usr/local/share/fonts "$HOME/.local/share/fonts" --mode ascii
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/benchmark.py \
    /usr/share/fonts /usr/local/share/fonts "$HOME/.local/share/fonts" --mode latin1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/benchmark.py \
    /usr/share/fonts /usr/local/share/fonts "$HOME/.local/share/fonts" \
    --mode latin1 --zostaw-akcenty --chars "ćńóśźĆŃÓŚŹ"

# kontrola rastrowa
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/raster_check.py \
    /usr/share/fonts /usr/local/share/fonts "$HOME/.local/share/fonts" --mode ascii

# najgorsze przypadki
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/show_cases.py /tmp/worst.png \
    --worst 8 --mode ascii --limit 25

# kalibracja (pojedynczy model)
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/calibrate.py \
    /usr/share/fonts /usr/local/share/fonts "$HOME/.local/share/fonts" \
    --model ogonek --style italic --limit 60 --iters 400 --restarts 1

# pełna kalibracja sześciu modeli (w tle, /usr/bin/time)
for style in sans serif italic; do for model in ogonek stroke; do
  .venv/bin/python -u tools/calibrate.py /usr/share/fonts /usr/local/share/fonts \
      "$HOME/.local/share/fonts" --model $model --style $style \
      --limit 60 --iters 400 --restarts 1
done; done

# porównanie przed/po jednym kodem (stare modele + stary detektor szeryfów)
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/before_after.py ascii|latin1

# kopia HEAD do porównań
git archive HEAD FontPL | tar -x -C /tmp/head_fontpl
```

Skrypt porównawczy (`/tmp/before_after.py`) podmienia w module `synth` stare modele (`OLD`) oraz
stary detektor szeryfów (`old_serif`) i liczy oba stany **tym samym kodem pomiarowym** — różnica
jest różnicą modeli i detektora, a nie kodu pomiarowego.

---

## 5. Pomiary przed/po

### 5.1 ASCII (1764 pomiarów, 98 krojów)

| | przed | po |
|---|---|---|
| IoU litery | 0,9246 | 0,9238 |
| IoU znaku (średnia) | 0,5531 | **0,5544** |
| IoU znaku (mediana) | 0,580 | 0,575 |
| IoU paścia | 0,4852 | **0,4899** |
| wyniki < 0,10 | 61 | **55** |
| **ogonki** (392) — IoU znaku | 0,4835 | **0,4906** |
| **ogonki** — mediana | 0,557 | 0,543 |
| **ogonki** — IoU paścia | 0,3566 | **0,3787** |
| **ogonki** — wyniki < 0,10 | 34 | **25** |

### 5.2 Latin-1 (1568 pomiarów, 98 krojów)

| | przed | po |
|---|---|---|
| IoU litery | 0,9286 | 0,9278 |
| IoU znaku | 0,5995 | **0,6009** |
| IoU paścia | 0,5090 | **0,5143** |
| wyniki < 0,10 | 47 | **41** |
| ogonki < 0,10 | 34 | **25** |

### 5.3 Podział na style (ASCII, po)

| styl | n | mediana IoU znaku | poniżej 0,10 |
|---|---|---|---|
| bezszeryfowy | 468 | 0,627 | 7 (1%) |
| szeryfowy | 450 | 0,560 | 24 (5%) |
| pochyły | 846 | 0,559 | 24 (3%) |

### 5.4 Tryb `--zostaw-akcenty` (980 pomiarów, 98 krojów)

| znak | IoU znaku | znak | IoU znaku |
|---|---|---|---|
| `ó` | 0,791 | `Ć` | 0,705 |
| `ń` | 0,783 | `Ń` | 0,714 |
| `ć` | 0,752 | **`Ó`** | **0,529** |
| `ś` | 0,736 | `Ś` | 0,711 |
| `ź` | 0,713 | `Ź` | 0,751 |

Średnie: litery 0,9585, znak 0,6874, paście 0,6460. Style: sans 0,750 (5/260), serif 0,696
(4/250), pochyły 0,726 (2/470). `Ó` — kreska **22 jednostki em za nisko** względem projektanta;
to nowa, nieudokumentowana wcześniej luka.

### 5.5 Kontrola rastrowa (1764 pomiary, 98 krojów, 96 px/em)

| | wartość |
|---|---|
| korelacja rangowa (Spearman) | **+0,920** |
| średnia różnica `raster − wektor` | **−0,045** |
| średnia różnica bezwzględna | 0,061 |

Próbka 12 krojów (to samo po poprawce ramki): +0,966 / −0,041 / 0,049 / największa 0,305.

---

## 6. Rekalibracja modeli — parametry, wyniki, czasy

| model | IoU w paście przed → po | czas |
|---|---|---|
| `OGONEK` (sans, 48 krojów) | 0,617 → **0,634** | 270 s |
| `STROKE_SANS` | 0,294 → 0,294 | 19 s |
| `OGONEK_SERIF` (25 krojów) | 0,395 → 0,398 | 136 s |
| `STROKE_SERIF` | 0,316 → 0,316 | 14 s |
| `OGONEK_ITALIC` (25 krojów) | 0,329 → **0,406** | 164 s |
| `STROKE_ITALIC` | 0,284 → 0,292 | 18 s |

Łącznie **~10,4 min** na sześć modeli zamiast ~30 min na sam model. Kreska `ł` jest 10× tańsza
niż ogonek, bo ma mniej parametrów. Skan katalogu systemowego: ~10 s → **3,8 s** z cache.

Ostateczne wartości w `fontpl/synth.py`:

```
OGONEK         attach 0.744/0.307/0.480/0.599  bulge 0.161 bend 0.192 bottom_x 0.002
               depth 0.184 tip_x 0.072 tip_rise 0.966 root 0.641 tip 1.223 swell 0.065 size -0.002
OGONEK_SERIF   attach 0.742/0.150/0.765/0.466  bulge 0.184 bend 0.143 bottom_x 0.003
               depth 0.209 tip_x 0.021 tip_rise 0.450 root 0.678 tip 1.918 swell 0.088 size -0.006
OGONEK_ITALIC  attach 0.898/0.299/0.708/0.432  bulge 0.163 bend 0.155 bottom_x 0.003
               depth 0.200 tip_x 0.027 tip_rise 0.471 root 0.929 tip 1.673 swell 0.033 size -0.005
STROKE_SANS      0.503 0.470 0.540 0.531 0.960 0.812 0.999 1.614 0.907 0.977
STROKE_SERIF     0.526 0.489 0.632 0.605 0.929 0.968 1.024 1.591 1.121 1.148
STROKE_ITALIC    0.527 0.490 0.526 0.533 1.137 1.146 1.296 1.803 0.983 1.092
```

---

## 7. Decyzje projektowe (co i dlaczego)

1. **Model dobierany wg szeryfowości, nie pochylenia.** To dało największy zysk: katastrofy
   ogonków 34 → 25. Wcześniej pochylony bezszeryfowy (oblique) dostawał model kursywny.
2. **Hak zaimplementowany, ale wyłączony** (`hook_len=0`). Zmierzono, że nie poprawia wyniku
   (skan parametrów: najlepsza mediana 0,530 z hakiem vs 0,543 bez haka, 188 próbek kursywnych).
   Pola haka **wyłączono z optymalizacji** (`HOOK_FIELDS` w `skip_fields()`), bo optymalizator
   potrafił wykorzystać hak jako zdegenerowaną plamkę przy kolanie. Włączyć można ręcznie
   przez `--start`.
3. **Kalibracja optymalizuje miarę w paście**, benchmark raportuje wszystkie trzy miary —
   kompatybilność liczb historycznych zachowana, a cel optymalizacji jest ciągły.
4. **Cache korpusu musi przywracać stan fontu** (`usable()` → `has_real`).
5. **Wiarygodny pomiar wymaga porównania „przed/po” jednym kodem na jednym korpusie.**
   Bez tego każda zmiana kodu pomiarowego mogła wyglądać jak zmiana jakości.
6. **Błąd `difference` w pathops opisany, nie naprawiony** (decyzja użytkownika z 21.11):
   5 wyników na 1764 jest fałszywie niskich; kod pomiarowy nietknięty, problem udokumentowany
   w `FontPL/README.md` i w sekcji 5.3 poprzedniego audytu.

### 7.1 Odkrycia pomiarowe (zostały w kodzie jako ostrzeżenia)

**Skokowa miara.** Odejmowanie litery bazowej od narysowanego znaku daje wynik skokowy: gdy
ogonek wchodzi na literę, znika z niego cały kawałek. Dwa praktycznie identyczne modele
(IoU między nimi 0,991, ramka różni się o 0,6 jednostki) dawały **0,344 i 0,453** średniej —
skok o 0,11 przy zmianie jednego parametru o 0,004. Po wprowadzeniu `band_iou` ta sama zmiana
daje **0,3288 → 0,3294**. Wyniki kalibracji sprzed tej poprawki nie były wiarygodne — dlatego
modele przeliczono od nowa.

**Błąd ramki w mierze rastrowej.** Pierwsza wersja rysowała glif od „pióra” w ramce 4×size,
ale kotwica Pillowa (`la`) trzymała linię bazową przy dole ramki — ogonek i wszystko poniżej
linii bazowej wypadało poza obraz. `ą` renderowało się wtedy **piksel w piksel jak `a`**
(1448 px dla obu), a maska znaku była pusta. Po kotwiczeniu do linii bazowej (`anchor="ls"`)
i przesunięciu pióra w środek ramki mask jest kompletna. Dodano test regresyjny.

**Błąd `difference` w skia-pathops (5/1764).** W tych przypadkach `difference` zwraca pole
**większe** niż cała litera (261 118 przy polu litery 184 888), więc znak wygląda, jakby go
w ogóle nie odjęto. Wszystkie dotyczą kreski lustrowanej z U+0060 (`DejaVu Sans Book`,
`DejaVu Serif Book`, `DejaVu Serif Condensed`, `Noto Serif Bold`, `Noto Serif Display Bold`).
Przykład: `ó` w `Noto Serif Bold` — wektor **0,079**, raster **0,970**. Litera jest w
rzeczywistości dobra (tak wynika z rasteryzacji gotowego fontu), to operacja boolowska kłamie.
**Znane ograniczenie**: te 5 wyników w raportach jest fałszywie niskich.

---

## 8. Ślepe zaułki — co nie zadziałało (nie powtarzać)

| próba | wynik |
|---|---|
| Subsetting fontów, żeby przyspieszyć kalibrację | nie przyspiesza — operacje boolowskie idą po tych samych ścieżkach |
| Pochylenie wokół `root[1]` vs wokół `0` | identyczny wynik |
| Hak jako osobny obrys (oś przebudowująca i addytywna) | nie poprawia mediany (0,530 vs 0,543) |
| Adaptacyjny `tip_x` zależny od prawej krawędzi litery bazowej lub od pochylenia kroju | poprawa ≤ +0,01 mediany |
| `multiprocessing.Pool` w `calibrate.py` | przy błędzie inicjalizacji rodzic wisiał do timeoutu (10 min) → `ProcessPoolExecutor` |
| `pathops.Path` w `pickle` | nie serializuje się — dane próbek przekazujemy workerom przez fork/inicjalizator |
| Równoległe przebiegi (benchmark + raster + kalibracja) | koniec pamięci: procesy ubijane (OOM), swap wyczerpany → praca sekwencyjna |
| `reference_fonts(dirs, "ó")` (inny zestaw znaków) | nowy klucz cache → pełny rescan → OOM przy otwieraniu fontów |

Badania ogonka kursywnego (skrypty robocze w `/tmp/fontpl_research/`, nie w repo):
`ogonek_measure.py`, `ogonek_shear_test.py`, `ogonek_fit.py`, `ogonek_grid.py`, `ogonek_grid2.py`,
`ogonek_rule.py`, `ogonek_adaptive.py`, `ogonek_models.py`, `ogonek_rule2.py`, `hook_scan.py`,
`hook_final.py`, `rules_final.py`, `measure_align.py`, `before_after.py`, `dump_marks.py`,
`inspect_path.py`, `inspect2.py`, `serif_check.py`, `repro_big.py`.

---

## 9. Co zostało otwarte (poza wdrożonym zakresem)

1. **Wielkie `Ó`** — kreska z dawcy `É` ląduje 22 jednostki em za nisko; mediana 0,529 przy
   `ó` 0,791. Wymaga innego ustawienia kreski nad wersalem.
2. **Kroje z „zmienioną literą bazową”** dla `ą` (DejaVu Serif Italic, Noto Serif Italic) —
   projektant narysował `ą` jako inną literę; to inna litera, nie znak dodany.
3. **Kreska `ł`** — najsłabszy element (IoU 0,36–0,46); model to prosty równoległobok, a
   projektanci często rysują ją zakrzywioną (propozycja 6 z poprzedniego audytu).
4. **`--poszerz-l`** dla 39 krojów, w których projektant poszerza `ł` (propozycja 7).
5. **CI** — brak `ruff` i brak uruchamiania testów w GitHub Actions (propozycja 8).
6. **Znane ograniczenie miary** — 5/1764 wyników fałszywie niskich (7.1).

---

## 10. Commity

```
72f4526  FontPL: wspólna logika pomiaru, tryb --zostaw-akcenty, kontrola rastrowa, --worst
52bbfa3  FontPL: naprawiony detektor szeryfów, dobór modelu ogonka wg szeryfowości, hak
c0fd817  FontPL: kalibracja z cache, wczesnym zatrzymaniem i gładką miarą (propozycja 12)
663f0f7  FontPL: testy pomiaru, modeli i miary rastrowej (29 -> 41)
481571f  FontPL: dokumentacja zmian - README i audyt (propozycje 1-4 i 12)
```

Push: `6db94d1..481571f` → `origin master`.
