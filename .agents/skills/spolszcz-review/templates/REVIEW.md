# Przegląd EN↔PL (RRRR-MM-DD)

**Tłumacz (model):** … · **Recenzent (model):** … (inny model = recenzja krzyżowa)

Propozycje poprawek tekstu PL, pogrupowane w partie. Każda partia ma plik `docs/review-fixNN.json`. Tabele generuje `tools/review_tools.py table`. **Pogrubienie** oznacza zmieniany fragment.

`tools/review_tools.py completeness` wypisuje puste PL i identyczne EN/PL do ręcznej oceny (np. nazwy własne mogą pozostać bez zmian). `apply` nie zapisze PL ani REVIEW, dopóki w partii jest wpis `do decyzji`.

Ocena propozycji:
- **zalecana** — oczywisty błąd (sens, gramatyka, literówka, glosariusz, placeholder). Nałożona, jeśli użytkownik jej nie odrzuci.
- **do decyzji** — styl, ton, wybór słowa albo niepewny kontekst. Nałożona dopiero po akceptacji.
- Po rundzie użytkownika: **przyjęta**, **odrzucona** albo **zmieniona** (wersja użytkownika).

## Podsumowanie

| Partia | Zakres | Plik | Zalecane | Do decyzji | Stan |
|---|---|---|---:|---:|---|
| 1 | partie 0–3 (UI) | `review-fix01.json` | 0 | 0 | propozycje |

**Do decyzji użytkownika:** partie 1 (0 wierszy). Wpisz uwagi, np. „1: przyjmij wszystko poza `Klucz_X`”.

## Wnioski z review

**Wzorce błędów**

| Kategoria | Propozycji | Przykładowe ID | Przyczyna | Poprawione w całym korpusie |
|---|---:|---|---|---|
| np. kalka „zgaduję” | 0 | `Klucz_X` | dosłowne „I guess” | tak / nie / do decyzji |

**Decyzje terminologiczne** (dopisane do glosariusza): …

**Najsłabsze obszary:** …

**Wnioski ogólne** (niezależne od tej gry — `spolszcz-lekcje` przenosi je do toolboxa):
- …

---

## Partia 1 — partie 0–3 (UI)

**Uwagi**
- Jedno zdanie na powtarzający się problem i decyzję, np. „Hugo” w przypadkach zależnych → „Hugona”, zgodnie z glosariuszem.

<!-- tabela: docs/review-fix01.json -->
<!-- /tabela -->

## Partia N — pliki poza głównym formatem (ręcznie)

| Plik / klucz | Oryginał | Jest aktualnie | Propozycja | Ocena |
|---|---|---|---|---|
