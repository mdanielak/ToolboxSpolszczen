---
name: ocen-spolszczenie-smart
description: Końcowa, przekrojowa ocena gotowego spolszczenia 1–10 (jakość tłumaczenia, wierność, klimat, technikalia) na próbce ok. 200 wierszy wybranej skryptem - UI, sceny z początku/środka/końca gry, głosy kilku postaci, nazwy własne - z dowodami; raport docs/REVIEW-<data>.md. Uruchamiaj na samym końcu, po paczce.
---

# ocen-spolszczenie-smart

Ostatni etap procesu: po `package` (i `spolszcz-lekcje`) albo na żądanie (`/ocen-spolszczenie-smart`).
To **ocena, nie poprawianie** i nie pełne review (to robi `spolszcz-review`): niczego w tłumaczeniu,
integracji ani paczce nie zmieniaj. Zapisy: `docs/REVIEW-RRRR-MM-DD.md` (dzisiejsza data; gdy plik
istnieje — `-2`, `-3`…) i robocza próbka w `work/ocena/`. Wykonuje subagent `reviewer`
(orchestrator przekazuje ścieżkę projektu, ścieżkę paczki i ten skill); zasady pracy i zgód:
`.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`).

Budżet: próbka ~200 wierszy + krótkie fragmenty dokumentów + pomiary skryptami. Czego nie da się
ustalić w tym budżecie, zapisz w raporcie jako „nie ustalono” — nie czytaj więcej.

## 1. Fakty techniczne (skrypty, nie czytanie)

- `tools/review_tools.py validate` i `completeness` — błędy placeholderów/tagów, braki, puste PL,
  PL == EN (kandydaci, nie automatycznie błędy). Liczbę wpisów i odsetek przetłumaczonych podaje
  skrypt próbki (sekcja 2).
- **Dokumenty czytaj wybiórczo, nigdy w całości** (`REVIEW.md` bywa ponad 900 KB): najpierw
  `grep -n '^#' plik`, potem tylko potrzebny fragment (każdy do ok. 150 wierszy):
  `docs/REVIEW.md` — „Podsumowanie”, otwarte „do decyzji” policz `grep -c`, bez tabel propozycji;
  `docs/POSTEP.md` — ostatni wpis; `docs/FONT.md` — wnioski i akceptacja wyglądu;
  `ANALIZA.md` — silnik, platformy, sposób integracji; `docs/PAKOWANIE.md` — wykonane i niewykonane
  testy, **czy działanie potwierdzono w grze**.

## 2. Próbka przekrojowa (skrypt)

1. Ustal z glosariusza (sekcja postaci) i kilku kluczy dialogów **3–5 postaci**: główną, 2–3
   poboczne o różnym charakterze, jedną epizodyczną. Sprawdź, gdzie gra zapisuje mówiącego —
   w kluczu (np. `DIAL_…_PIETRO_…`), w tekście (`Kapitan: …`) czy w nazwie sceny — i ułóż wzorce.
2. Skopiuj `templates/probka.py` do `tools/` (jeśli go nie ma) i uruchom z katalogu projektu:

   ```sh
   python tools/probka.py --postac "WZORZEC1" --postac "WZORZEC2" --postac "WZORZEC3" \
       [--sceny "WZORZEC_KLUCZY_DIALOGÓW"] -o work/ocena/probka.tsv
   ```

   Skrypt wybiera powtarzalnie (ziarno = data) ok. 200 wierszy PL ≠ EN, po równo z początku,
   środka i końca gry: interfejs (~40), fragmenty scen dialogowych (~70, kolejne wiersze),
   wypowiedzi wskazanych postaci z pierwszej i drugiej połowy gry (~40), wiersze z nazwami
   własnymi z glosariusza (~20), najdłuższe teksty (~15), reszta losowo. Gdy „sceny” trafiają
   na opisy przedmiotów zamiast rozmów, podaj `--sceny` (wzorzec kluczy plików dialogowych).
3. Czytaj `probka.tsv` grupami; przy wątpliwym miejscu doczytaj kontekst tylko tego klucza
   (sąsiednie wiersze), nie cały plik.

## 3. Sprawdzenia w całym tekście (grep, tanio)

- **Nazwy własne:** dla 10–15 najważniejszych nazw z glosariusza (postacie, miejsca, mechaniki)
  policz w PL formę zgodną z glosariuszem i formy odbiegające (grep); sprawdź 2–3 zdania
  z odmianą każdej nazwy. Niespójność = konkretne ID w raporcie.
- **Głos postaci:** dla każdej z wybranych postaci porównaj wypowiedzi z początku i końca gry
  (z próbki): forma zwracania się (ty/pan/pani), rodzaj gramatyczny mówiącego, rejestr, tiki
  językowe. Zmiana bez powodu fabularnego = problem klimatu.
- **Kalki:** `grep -c` po typowych kalkach („zgaduję”, „pozwól mi”, „mam na myśli”, „brzmi jak”)
  w całym PL — liczba trafień, 2–3 przykłady.

## 4. Kryteria i skala

Każde kryterium 1–10, z uzasadnieniem i **3–5 przykładami z ID** (także pozytywnymi):

| Kryterium | Co oceniasz |
|---|---|
| **Jakość tłumaczenia** | polszczyzna: gramatyka, odmiana, interpunkcja, szyk, naturalność; kalki, literówki |
| **Wierność** | sens zgodny z EN, brak pominięć i dopisków, liczby/warunki mechanik, terminy glosariusza, spójność nazw w całym tekście |
| **Klimat** | ton i rejestr gry, głosy postaci i ich spójność w czasie, humor i gry słów, nazwy własne; czy brzmi jak gra napisana po polsku |
| **Technikalia** | placeholdery/tagi, kompletność, mieszczenie się w UI, fonty i polskie znaki, integracja, instalacja/odinstalowanie, potwierdzenie w grze |

Kotwice: **10** — poziom profesjonalnej lokalizacji, w próbce nie ma do czego się przyczepić;
**8–9** — bardzo dobre, pojedyncze drobiazgi; **6–7** — dobre, zauważalne, ale nieblokujące
usterki; **4–5** — zrozumiałe, częste błędy lub nienaturalność; **1–3** — maszynowe, mylące lub
niekompletne. Oceniaj całą próbkę, nie najlepsze fragmenty; jedna grupa wyraźnie słabsza
(np. UI albo jedna postać) obniża ocenę i trafia do najważniejszych problemów.

Twarde ograniczenia: błąd blokujący (crash, brak polskich znaków w używanym foncie, zepsute
placeholdery w > 1% wpisów, < 90% przetłumaczonych) → technikalia ≤ 4; działanie niepotwierdzone
w grze → technikalia ≤ 7 (napisz to wprost). Ocena końcowa = 0,3 jakość + 0,3 wierność +
0,2 klimat + 0,2 technikalia, zaokrąglona do 0,5, i nie wyższa niż najniższe kryterium + 3.

## 5. Raport

Według `templates/REVIEW-ocena.md`: tabela ocen, werdykt w 2–3 zdaniach, metoda (liczby
z `probka.py`, wzorce postaci, ziarno — ocena ma być powtarzalna), uzasadnienia z przykładami,
wyniki sprawdzeń z sekcji 3, liczby techniczne, najważniejsze problemy (waga: blokujący / poważny /
drobny) z ID, rekomendacje w kolejności zysku. Nie kopiuj dużych fragmentów EN/PL. Oceniaj
surowo i uczciwie — zawyżona ocena nie pomaga autorowi. Orchestratorowi zwróć tylko ocenę
końcową, oceny kryteriów i ścieżkę raportu.
