---
name: ocen-spolszczenie-full
description: Pełna ocena spolszczenia 1–10 (jakość tłumaczenia, wierność, klimat, technikalia) na podstawie CAŁEGO przekładu - gęstość błędów na 100 wierszy w każdym obszarze gry; raport docs/REVIEW-<data>-full.md. Drogi (czyta wszystko) - przed wydaniem 1.0 albo gdy ocena smart jest niepewna.
---

# ocen-spolszczenie-full

Pełna wersja `ocen-spolszczenie-smart`: te same kryteria, skala i raport, ale ocena opiera się na
**całym** przekładzie i zmierzonej gęstości błędów, a nie na próbce. To nadal **ocena, nie
poprawianie** — propozycji poprawek nie zapisuje (od tego jest `spolszcz-review`). Koszt: czyta cały
tekst gry (setki tysięcy tokenów i więcej) — uruchamiaj tylko na wyraźne polecenie
(`/ocen-spolszczenie-full`), np. przed wydaniem 1.0 albo gdy `ocen-spolszczenie-smart` dał wynik
niepewny lub sporny. Wykonuje subagent `reviewer` w jednej ciągłej sesji; zasady pracy i zgód:
`.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`).

Zapisy: `docs/REVIEW-RRRR-MM-DD-full.md` i roboczy licznik `work/ocena/full-liczniki.tsv`.

## 1. Przygotowanie

- Fakty techniczne i fragmenty dokumentów jak w `../ocen-spolszczenie-smart/SKILL.md`, sekcja 1
  (skrypty, dokumenty wybiórczo — nigdy całe `REVIEW.md`).
- Ustal 3–5 postaci (jak w smart, sekcja 2) — ich wypowiedzi oznaczaj w trakcie czytania.
- Jeśli `work/ocena/full-liczniki.tsv` istnieje z tą samą datą — **wznów** od pierwszej
  nieprzeczytanej partii; nie czytaj ponownie ocenionych.

## 2. Czytanie całości partiami — liczniki zamiast notatek

`tools/review_tools.py batches 100`, potem `show NR` dla każdej partii po kolei, EN i PL obok siebie
(PL ≠ EN; puste i PL == EN sprawdza `completeness`). Dla każdej partii dopisz **jeden wiersz** do
`work/ocena/full-liczniki.tsv`:

`partia | obszar (UI / dialogi / opisy / samouczki / inne) | wierszy | sens | gramatyka-odmiana |
kalka-nienaturalność | terminy-glosariusz | ton-głos-postaci | literówki-interpunkcja |
placeholdery-tagi | najgorsze ID (maks. 3) | postacie w partii`

Licz każdy wiersz z błędem raz, w najpoważniejszej kategorii. Po zapisie licznika przejdź do
następnej partii bez kończenia tury i **nie przenoś tekstu partii dalej** — w kontekście zostają
tylko liczniki i ID. Nie zapisuj propozycji poprawek; wyjątkowo poważne błędy (zły sens w kluczowej
scenie, zepsuty placeholder) oznacz w kolumnie „najgorsze ID”.

## 3. Ocena z gęstości błędów

Z `full-liczniki.tsv` policz (skryptem albo prostym zsumowaniem) liczbę błędów na 100 wierszy:
całość, każdy obszar i każda kategoria. Kotwice dla **jakości** (gramatyka, kalki, literówki)
i **wierności** (sens, terminy, placeholdery):

| błędów / 100 wierszy | ocena |
|---:|---:|
| ≤ 0,5 | 9–10 |
| ≤ 1,5 | 8 |
| ≤ 3 | 6–7 |
| ≤ 6 | 4–5 |
| > 6 | 1–3 |

**Klimat** — kolumna ton-głos-postaci plus spójność każdej z wybranych postaci w kolejnych partiach
(forma zwracania się, rodzaj, rejestr) i sprawdzenia nazw własnych / kalk z
`../ocen-spolszczenie-smart/SKILL.md`, sekcja 3. **Technikalia**, kotwice skali, twarde ograniczenia
i wzór oceny końcowej — dokładnie jak w smart, sekcja 4. Obszar z gęstością dwukrotnie wyższą niż
średnia jest najważniejszym problemem raportu.

## 4. Raport

Szablon `../ocen-spolszczenie-smart/templates/REVIEW-ocena.md`, z tytułem „Pełna ocena…” i w miejscu
opisu próbki: liczba przeczytanych partii i wierszy, tabela **gęstości błędów** (obszar × kategoria),
5 najgorszych partii z ID oraz porównanie z ostatnią oceną smart (jeśli istnieje `docs/REVIEW-*.md`):
czy próbka dała podobny wynik. Orchestratorowi zwróć tylko ocenę końcową, oceny kryteriów i ścieżkę
raportu.
