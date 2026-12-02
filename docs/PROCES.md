# Proces spolszczenia — jak działa `/spolszcz`

Opis dla człowieka. Wiążące zasady dla agentów są w `providers/antigravity/workflow.md`,
`providers/codex/workflow.md` i `providers/claude/workflow.md`; ten plik ich nie zastępuje.

## 1. Cały przebieg

```
 ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
 │ game-recon   │─▶│ project-init │─▶│ extract-text │─▶│ glossary     │
 │ silnik, tekst│  │ repo <Gra>_  │  │ EN natywnie, │  │ terminy +    │
 │ fonty, lekcje│  │ Polish…, docs│  │ adapter,     │  │ tabela       │
 │ z INDEX.md   │  │ ANALIZA.md   │  │ walidator    │  │ Postacie     │
 └──────────────┘  └──────────────┘  └──────────────┘  └──────┬───────┘
        ┌────────────────────────────────────────────────────┘
        ▼
 ┌──────────────┐  ┌────────────────────────────────────────────────┐
 │ fontpl-v2    │─▶│ KALIBRACJA (5–10% gry: UI + początek)          │
 │ [fonts]      │  │ translate [translator] → import próbny →       │
 │ sprawdź PL,  │  │ spolszcz-review [reviewer] tylko tego zakresu  │
 │ brak→generuj │  │ → zmiany glosariusza i tabeli Postacie         │
 └──────────────┘  └───────────────────────┬────────────────────────┘
                                           ▼
                    ◆ BRAMKA 1 — Ty: font, poprawki kalibracji,
                    ◆ zmiany glosariusza, wnioski
                                           │
        ┌──────────────────────────────────┘
        ▼
 ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────┐
 │ translate: reszta│─▶│ integracja       │─▶│ spolszcz-review      │
 │ [translator]     │  │ i walidacja      │  │ [reviewer]           │
 │ ta sama sesja,   │  │ plugin/instalator│  │ od pierwszej nie-    │
 │ z wnioskami      │  │ na kopiach       │  │ przejrzanej partii   │
 └──────────────────┘  └──────────────────┘  └──────────┬───────────┘
        ┌───────────────────────────────────────────────┘
        ▼
 ◆ BRAMKA 2 — Ty: decyzje po REVIEW.md
        │
        ▼
 nałożenie [helper] → ponowna integracja → archiwizacja review
        │
        ▼
 package (ZIP + instalator + CZYTAJ_MNIE)
        │
        ▼
 spolszcz-lekcje (lekcje silnika, glosariusz serii, typowe błędy → toolbox)
        │
        ▼
 ocen-spolszczenie-smart [reviewer] → docs/REVIEW-<data>.md (ocena 1–10)
```

- Prostokąty to etapy (skille), `[…]` to subagent, który je wykonuje. Bez nawiasu pracuje główna
  sesja (orchestrator).
- Pytają Cię tylko dwie bramki (◆). Resztę procesu agent prowadzi sam.
- W danej chwili zapisuje tylko jeden agent. Tłumaczenie idzie sekwencyjnie, jednym tłumaczem.
- Duża gra (`review_tools.py rozmiar` → `tryb: duża gra`) zmienia tylko krok „translate: reszta”:
  idzie porcjami, każda w nowej sesji tłumacza i z przeglądem kroczącym (rozdział 3).

## 2. Fonty — najpierw sprawdź, potem generuj

```
 fontpl-v2
    │
    ├─ 1. ustal renderer (TTF/OTF, atlas TMP/SDF, bitmapa, fallback silnika)
    │
    ├─ 2. czy fonty/atlasy gry mają ąćęłńóśźż (i wielkie)?
    │        │
    │        ├─ TAK ──▶ nie generuj; obejrzyj tylko wygląd ──▶ akceptacja w bramce 1
    │        │
    │        └─ NIE ──▶ 3. FontPL dorysowuje brakujące litery
    │                      (unity-napraw / napraw / tmp-wstaw / glify)
    │
    └─ 4. integracja w grze i podgląd przed/po
```

Dawny sposób (bez FontPL) jest nadal dostępny jako `deprecated-fontpl`, tylko na wyraźne polecenie.

## 3. Kalibracja — po co 5–10% przed resztą

```
 bez kalibracji:   [tłumaczenie 100%] ─────────────▶ [review] → błąd systematyczny
                                                       powtórzony w całej grze

 z kalibracją:     [5–10%] → [review] → glosariusz / Postacie / wnioski
                                │
                                ▼  (bramka 1)
                   [reszta 90–95% — już z poprawionymi zasadami] → [review]
```

Błędy systematyczne (zła forma ty/pan, rodzaj postaci, zła nazwa terminu) wychodzą na małym
fragmencie. Poprawia się wtedy zasady, a nie tysiące wierszy. Końcowe review nie czyta ponownie
zakresu kalibracji.

**Duża gra** (ponad 100 000 słów EN według `tools/review_tools.py rozmiar`): po bramce 1 reszta
idzie porcjami (rozdział/akt albo ok. 40 000 słów), a każda porcja ma własną pętlę:

```
 [porcja N: nowa sesja translator] → validate zakresu → [reviewer: review kroczący]
        ▲                                                   │
        │                        „zalecana” nałożone bez pytania, „do decyzji” odłożone
        │                                                   ▼
        └──── glosariusz + wnioski + punkt wznowienia ◀── archiwizacja review

 po ostatniej porcji: końcowe review (+ odłożone „do decyzji”) → BRAMKA 2
```

## 4. Pętla wniosków — toolbox uczy się z każdej gry

```
 spolszcz-review ──▶ REVIEW.md: „Wnioski z review”
                     │  (wzorce błędów, decyzje terminów, najsłabsze obszary)
                     ▼
 spolszcz-lekcje ──▶ translate/references/typowe-bledy.md   (błędy niezależne od gry)
               ──▶ glossary/references/<gra>.md           (glosariusz dla serii)
               ──▶ game-recon/references/engines/cases/   (lekcje techniczne silnika)
                     │
                     ▼
 następna gra: translate czyta typowe-bledy.md od pierwszej partii
```

## 5. Stan projektu w plikach (wznawianie i krótkie dokumenty)

```
 <Gra>_PolishTranslation/
 ├── ANALIZA.md                 silnik, formaty, decyzje techniczne
 ├── translation/glossary.md    terminy + tabela Postacie
 ├── docs/POSTEP.md             stan bieżący + 3 ostatnie wpisy (+ stan kalibracji)
 ├── docs/REVIEW.md             stan, wnioski, OTWARTE rundy, spis archiwum
 ├── docs/review-fixNN.json     propozycje otwartych rund
 ├── docs/REVIEW-<data>.md      ocena 1–10 (smart / full)
 ├── docs/archiwum/             zamknięte rundy review (+ review/ z ich review-fixNN.json)
 │                              i stare wpisy POSTEP
 └── tools/                     review_tools.py (wspólny, podmieniany z toolboxa),
                                review_adapter.py (jedyny plik pod format gry),
                                archiwizuj_review.py
```

`/spolszcz-kontynuuj` czyta ANALIZA, glosariusz, POSTEP i status Git, po czym wznawia pracę
od pierwszego niegotowego ID. Archiwum przy wznawianiu nie jest czytane, dzięki czemu
wznowienie jest tanie także po długim projekcie.

## 6. Kontrola jakości — trzy narzędzia

```
                  koszt     co daje                                kiedy
 spolszcz-review  wysoki    poprawki do akceptacji + wnioski       kalibracja, potem całość
 ocen-…-smart     niski     ocena 1–10 z próbki 200 wierszy        na końcu każdego wydania
 ocen-…-full      b.wysoki  ocena 1–10 z gęstości błędów (całość)  przed 1.0 / gdy smart niepewny
```

**Recenzja krzyżowa:** zainstaluj w tej samej grze drugi toolbox (`instaluj-toolbox --all`)
i uruchom review albo ocenę innym modelem. Przykład: tłumaczenie z Gemini, ocena w Claude Code.

## 7. Instalacja i aktualizacja

```
 instaluj-toolbox --agy | --codex | --claude --katalog-gry <gra>   jeden provider
 instaluj-toolbox --all --katalog-gry <gra>                        wszystkie trzy
 instaluj-toolbox --wszystkie-gry [--katalog <dir>] [--podglad]
                                                                   każda gra ze Steama (+ katalogi),
                                                                   tylko providery już zainstalowane
```

Aktualizacja robi backup zmienianych plików i nie nadpisuje notatek silników z lokalnymi
lekcjami. Niczego nie usuwa: pliki, które zniknęły z toolboxa, tylko wypisuje do ręcznego usunięcia.

## 8. Wydanie dla gracza

```
 Unity ─────────▶ plugin BepInEx (C#) ──┐
                                        ├─▶ instalator kopiujący (instaluj/odinstaluj,
 inne silniki ──▶ pliki gry PL ─────────┘     .bat/.ps1/.sh, kopia oryginałów)
                                              + CZYTAJ_MNIE.txt + ZIP
```

Instalator kopiujący zapisuje sumy wgranych plików (`installed.tsv`). Gdy aktualizacja gry nadpisze
spolszczenie, ponowna instalacja odświeża kopię oryginału, więc odinstalowanie nie wgra starych plików.
