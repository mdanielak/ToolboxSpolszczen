# Audyt — stan danych i prac (MiniMax, 2026-11-20)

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
