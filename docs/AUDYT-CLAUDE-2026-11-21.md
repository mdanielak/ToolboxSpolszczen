# Audyt FontPL i toolboxa — Claude, 2026-11-21

Ocena audytów MiniMaxa ([`AUDYT-MINIMAX-2026-11-20.md`](AUDYT-MINIMAX-2026-11-20.md),
[`AUDYT-MINIMAX-2026-11-21.md`](AUDYT-MINIMAX-2026-11-21.md)), wdrożone poprawki i pomiary.
Wszystkie liczby poniżej są zmierzone; skrypty eksperymentów nie trafiły do repo (są opisane).

## 1. Ocena audytu MiniMaxa

Mocne strony: uczciwe „przed/po” tym samym kodem, zapisane ślepe zaułki, realne błędy znalezione
i naprawione (detektor szeryfów, artefakt cache korpusu, ramka rastra ucinająca ogonek, zawieszanie
`multiprocessing.Pool`).

Słabe strony (sprawdzone):

| teza / element | stan faktyczny |
|---|---|
| „IoU paścia” w benchmarku | liczyła **całą literę FontPL** wobec **samego znaku** projektanta (`band_iou(ours, real_mark)`), więc w pasie po naszej stronie była też litera bazowa: dla `ł` 0,08 przy realnym 0,36 (znak) / 0,80 (cała litera w pasie). Kalibracja używała tej samej funkcji na innych operandach. |
| „`Ó` 22 jednostki za nisko” | mediana `dy` = 0; problem był **poziomy** (kreska ~26‰ em w lewo) — skutek przenoszenia odchylenia z `É` względem `top_center` (korelacja É→Ó tylko +0,30). Statystyki `dx/dy` były zaśmiecone okruchami `difference` (mediana \|dy\| dla `ó` 110‰ em). |
| „błąd `difference` w 5/1764” | częstszy: w próbce 17 krojów (samo `ó`) 3 miały pole różnicy większe niż całe `o`. |
| zyski kalibracji | +0,0013 średniej, mediany w dół; liczone na tych samych krojach, na których kalibrowano (brak sprawdzianu), a rodziny są skorelowane (klony URW, warianty Display). |
| `calibrate.py` | callback `_Stopper` liczył stratę drugi raz w każdej iteracji (cały korpus); `except Exception: 0.0` chował błędy. |
| numeracja propozycji | przesunięta o jeden względem listy źródłowej; **propozycja 12** (przeniesienie `extract_texts.py` Milki do toolboxa) nie została wykonana. |

## 2. Nowa miara: pokrycie siatki zamiast booleanów (`fontpl/coverage.py`)

Pole konturu liczone jest bezpośrednio: dla każdego wiersza siatki dokładne (w poziomie) odcinki
tuszu wg reguły nonzero, jak TrueType/CFF. Suma kształtów = wspólna lista odcinków, „litera minus
litera bazowa” = `max(0, pokrycie − pokrycie bazy)` — wspólne krawędzie znoszą się liczbowo, nie ma
szwów ani IoU > 1. Pola zgodne z pathops co do 0,1%; ~40 ms na glif przy 1000 px/em.

* `measure.compare()` — trzy miary na pokryciu: litera, znak, **pas symetryczny** (całe litery
  w wierszach znaku), środek masy zamiast ramek (odporne na okruchy).
* `measure.MarkTarget` — cel kalibracji z tą samą definicją znaku; ciągły (test: krok parametru
  o 0,004 zmienia wynik < 0,01).
* `geometry.iou` bez `union`: I/(A+B−I), część wspólna obcięta do mniejszego operandu.
* `corpus.HOLDOUT` — sprawdzian wg **linii rysunku** (klony i warianty razem): 29 krojów
  (12 bezszeryfowych, 8 szeryfowych, 9 kursyw) poza kalibracją; `--split` w benchmarku i kalibracji.
* Wspólne wiaderka stylów (`synth.style_bucket`) w modelach, kalibracji i raporcie.

## 3. Jakość — co zmieniono i co z tego wyszło

**Przenoszenie kreski z dawcy** (`compose.transferred_x`, tabele `fontpl/accent_transfer.py`
z `tools/fit_accent_transfer.py`): dla każdej pary (dawca, cel) położenie = mediana + część
odchylenia dawcy, względem `top_center` albo środka ramki — wybór i waga walidacją leave-one-out
na części treningowej. Odchylenie względem środka ramki przenosi się dużo lepiej (É→Ó +0,87
zamiast +0,30, é→ź +0,72 zamiast 0,00), ale nie dla każdej pary — stąd tabela, nie jedna reguła.

Na sprawdzianie (te same 29 krojów, IoU znaku):

| tryb | przed | po |
|---|---|---|
| `--zostaw-akcenty`, `Ó` | 0,580 | **0,806** |
| `--zostaw-akcenty`, średnia 10 liter | 0,694 | 0,698 |
| Latin-1, średnia 16 liter | 0,588 | **0,595** (mediana 0,604 → 0,616, `Ń` 0,606 → 0,735) |

Cały korpus, nowa miara, przed → po: Latin-1 0,601 → **0,612** (mediana 0,620 → 0,630),
`--zostaw-akcenty` 0,691 → **0,718** (0,724 → 0,759). Sprawdzian vs część kalibracyjna po zmianie:
0,595 vs 0,620 (Latin-1), 0,698 vs 0,726 — tabele nie są przeuczone.

**Rekalibracja modeli (kreska `ł`, ogonek) — odrzucona.** Nowe modele z części treningowej są na
sprawdzianie gorsze: `ł` 0,394/0,311/0,319 → 0,383/0,287/0,296 (sans/serif/kursywa), ogonek
bezszeryfowy 0,594 → 0,566, mimo poprawy na treningu (0,629 → 0,637). Stare modele kalibrowano na
całym korpusie (łącznie ze sprawdzianem), więc ich wynik jest zawyżony, ale nowe nie są
dowiedzione lepsze — zostają stare. 14 parametrów na ~9 linii rysunku w wiaderku to za mało danych.

**Długość kreski `ł`/`Ł` — naprawiona.** Model wydłużał kreskę proporcjonalnie do grubości laski
(korelacja z laską +0,96), a u projektantów długość od laski nie zależy (−0,09): w krojach grubych
`ł` miało kreskę o 59% za długą. Teraz wysięg jest stały w em (mediany części kalibracyjnej, mierzone
w pasie kreski — bez stopki `L`, która zawyżała wysięg `Ł` do 0,30 em). Sprawdzian: `ł` 0,173 → 0,237,
`Ł` 0,483 → 0,513 (IoU znaku); grube kroje: 1,59 → 1,02 długości projektanta. Grubość kreski (belka `H`)
zgodna z projektantami w granicach 5–9% — bez zmian.

**Wysokość kreski `ł`** — najgorsze przypadki (mediana 0,04 dla `ł` w szeryfowych sprawdzianu)
to wolny wybór projektanta: rozrzut środka kreski 0,05 wysokości `l` (więcej niż grubość kreski).
Ani wysokość x, ani poprzeczki `t`/`f`/`e`/`H` jej nie przewidują (\|r\| ≤ 0,21; najlepsza
regresja 46 → 39‰ błędu). Ślepy zaułek, model bez zmian.

## 4. TextMeshPro: atlas bez własnych skryptów

Sesja Windblown (log Antigravity, 21.11): subagent `fonts` pracował 47 min, ~1,09 mln tokenów
wejścia / 298 tys. wyjścia na xhigh. Wywołania FontPL trwały sekundy; czas zjadły integracja
statycznego atlasu TMP (skrypty po 10–23 tys. tokenów wyjścia) i odtwarzanie TTF z atlasu SDF.

* `fontpl tmp-lista` — font assety TMP w bundlu/`.assets`: tryb, atlas, punkt, padding, tryb
  renderu, font źródłowy, brakujące litery (Windblown: oba bundle w 10 s).
* `fontpl tmp-wstaw` — kafelki w konwencji TMP (prostokąt/metryki jak FreeType; reguły ramki
  zmierzone na atlasach z gry: floor/ceil dla SDFAA, zaokrąglenie dla klasycznych SDF, pion
  zaokrąglony z hintingiem; rozpiętość pola = padding + 1 — błąd 2,8/255 na piksel wobec atlasu
  z edytora), pakowanie MaxRects, podwojenie atlasu z aktualizacją materiałów, tabele, kerning,
  zapis inline (bez `.resS`), ponowny odczyt. Bez `--ttf` — **kompozycja w atlasie**: baza piksel
  w piksel, znak z FontPL na kroju odtworzonym z atlasu (Windblown `LTMuseum`, bez TTF: 16 s).
* `fontpl tmp-podglad` — napis złożony z samego atlasu do akceptacji.

## 5. Toolbox

* `font-check` z FontPL jako domyślną warstwą glifów (`references/fontpl.md`, ładowane na żądanie);
  `fontpl-v2` to alias.
* Subagent `fonts` w Antigravity: `Effort: "medium"` (wcześniej domyślne xhigh).
* Wspólny `.venv`: `skia-pathops`, `numpy` w `requirements-tools.txt` — FontPL bez drugiego venv.
* Provider **Claude Code**: `INSTALUJ-TOOLBOX-CLAUDE.sh/.ps1`, `providers/claude/` (role z modelem
  i effort we frontmatter, workflow z `Agent`/`SendMessage`/`AskUserQuestion`), skille w
  `.claude/skills/`, blok w `CLAUDE.md`; wspólny rdzeń instalatora z `skills_target`/`agents_doc`.
* Skill **`ocen-spolszczenie-smart`** — ocena 1–10 (jakość tłumaczenia, wierność, klimat, technikalia)
  do `docs/REVIEW-<data>.md`, ostatni etap procesu we wszystkich workflow.
* `extract-text/templates/unity_mono_no_typetree.py` — parser Milki uogólniony (wynik identyczny:
  8877 kandydatów, 297 literałów `#US`).
* `find_family` po indeksie nazw (0,05 s, 32 MB zamiast ładowania wszystkich fontów systemu),
  CI (`.github/workflows/fontpl.yml`, ruff + testy, Linux/Windows), usunięty martwy kod haka.

## 6. Ślepe zaułki (nie powtarzać)

| próba | wynik |
|---|---|
| kreska nad wersalikiem podąża za wysokością litery (`dy = top − top_dawcy`) | gorzej (`Ó` 0,537 → 0,481) |
| jedna globalna reguła przenoszenia względem środka ramki | `Ó` lepiej, `ń`/`ź`/`Ś` gorzej — potrzebna tabela par |
| rekalibracja `ł` i ogonka na części treningowej | gorzej na sprawdzianie (sekcja 3) |
| wysokość kreski `ł` z wysokości x / poprzeczek | brak korelacji |
| `HINTED` z bitu 0x4 trybu renderu | błędne — kody SDF też mają ten bit; jawna lista trybów |

## 7. Co dalej

1. Większy, zróżnicowany korpus (Google Fonts OFL z polskimi literami: display, zaokrąglone,
   odręczne) — warunek lepszych modeli; kalibracja z walidacją krzyżową po liniach rysunku.
2. Stary format TMP (`m_glyphInfoList`, TMP < 1.4) w `tmp-wstaw`.
3. Aktualizacja katalogu Addressables (CRC/rozmiar) jako polecenie, wg lekcji Unity.
4. Test w grze: Windblown z bundlem z `tmp-wstaw` (offline nie potwierdza runtime).

## 8. Dziennik 2026-11-22 — proces `/spolszcz`

- **Fonty:** `fontpl-v2` jest domyślnym skillem — najpierw sprawdza polskie znaki w fontach, atlasach
  i fallbackach gry, generuje FontPL-em tylko brakujące. Dawny `font-check` działa bez zmian jako
  `font-deprecated` (tylko na wyraźne polecenie).
- **Ocena:** `ocen-spolszczenie-smart` (próbka 200 wierszy przekrojowo) i `ocen-spolszczenie-full`
  (cały przekład, gęstość błędów na 100 wierszy). Raporty mają pole „Tłumacz / Recenzent (model)”.
- **Wnioski z review:** `review-text` zapisuje w `REVIEW.md` sekcję „Wnioski z review”;
  `learn-project` przenosi wzorce ogólne do `translate/references/typowe-bledy.md`.
- **Tabela Postacie** w glosariuszu (rodzaj, ty/pan, ton, odmiana) — zmieniana tylko po kalibracji.
  Odrzucono osobny `translation/kontekst.tsv` (zbyt ciężki w utrzymaniu).
- **Kalibracja 5–10% gry** (UI + początek) z `review-text` tego zakresu i aktualizacją glosariusza
  przed bramką 1; reszta w tej samej sesji tłumacza.
- **Recenzja krzyżowa:** modele ról bez zmian; drugi toolbox w tej samej grze (`INSTALUJ-TOOLBOX-ALL`).
- **Archiwizacja review:** `archiwizuj_review.py` przenosi nałożone tabele do `docs/archiwum/`.
  Lekcja: nałożone tabele pozostawione w `REVIEW.md` zmieniają treść przy `table` (odtwarzanie
  wstecz od bieżącego PL), dlatego w pliku zostają wyłącznie otwarte tabele. Wynik w 6 grach:
  Troubleshooter 883 → 4 KB, Coromon 380 → 4 KB, DQ III 209 → 2 KB, Monster Sanctuary 169 → 12 KB,
  Romancing SaGa 2 159 → 2 KB, Beacon Pines 157 → 12 KB.
- **Instalatory:** `INSTALUJ-TOOLBOX-ALL` (trzy providery w projekcie) i `AKTUALIZUJ-WSZYSTKIE-GRY`
  (biblioteki Steam z `libraryfolders.vdf`, `--katalog`, tylko obecne providery, rzeczywiste ścieżki
  zamiast dowiązań — instalator odmawia pracy przez symlinki).
