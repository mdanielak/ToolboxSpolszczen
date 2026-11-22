---
name: translate
description: Przetłumacz tekst gry EN→PL sekwencyjnie jednym modelem.
---

# translate

Czytaj translation/glossary.md, zaakceptowaną próbkę oraz `references/typowe-bledy.md` (błędy
wyłapane w review poprzednich gier — unikaj ich od pierwszej partii). Tłumaczenie wykonuje
jeden subagent `translator`, zachowujący ciągłą sesję dla całego zakresu (patrz workflow providera).
Tłumacz naturalnie, z uwzględnieniem kontekstu i głosu postaci. Formy zwracania się (ty/pan),
rodzaj i odmianę postaci bierz z tabeli **Postacie** w glosariuszu; nie edytuj jej (nowa postać =
jeden dopisany wiersz). Zachowaj klucze, ID, strukturę, placeholdery, tagi i escape sequences.

## Dwa etapy: kalibracja, potem reszta

1. **Kalibracja — 5–10% gry** (nie mniej niż ok. 300 i nie więcej niż ok. 1500 wierszy PL ≠ EN):
   całe UI/menu oraz początek gry w kolejności plików (pierwsze sceny i dialogi, tak jak zobaczy je
   gracz). Zakres ID ustala orchestrator i zapisuje w `docs/POSTEP.md`. Po zakończeniu zakresu
   zatrzymaj się i oddaj wyniki — orchestrator robi review kalibracji i bramkę 1.
2. **Reszta** — w tej samej sesji tłumacza, po otrzymaniu wniosków z kalibracji (zmiany glosariusza,
   tabeli Postacie, powtarzające się błędy). Wnioski stosuj od pierwszej partii reszty; poprawek
   w zakresie kalibracji nie rób sam — nakłada je orchestrator po bramce 1.

Pracuj sekwencyjnie jednym modelem. Duże pliki obrabiaj partiami: zakończ,
sprawdź parse/format i placeholdery oraz zapisz jedną partię, po czym od razu
czytaj i tłumacz następną. Powtarzaj do końca zakresu bez kończenia tury między
partiami. Zgody, wznowienie i zapis POSTEP.md określa `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`).

Nie powtarzaj całego EN/PL w odpowiedziach dla orchestratora. Czytaj jedną scenę
lub rozsądną partię oraz potrzebny kontekst sąsiedni. Nie tłumacz ponownie gotowych
ID. Nie uruchamiaj per-partia osobnej sesji review. Adapter i reguły placeholderów
przygotuj raz; po zapisie uruchamiaj `tools/review_tools.py validate 20 PIERWSZE_ID OSTATNIE_ID`
dla bieżącej partii (nie dla nieprzetłumaczonych jeszcze wpisów), zamiast
wczytywać cały plik w celu ręcznego liczenia. Wyjście zawiera tylko liczniki
i ograniczoną listę błędów; dopasuj adapter do formatu gry przed użyciem.

Po całym tłumaczeniu wykonaj pełne `tools/review_tools.py validate`, a następnie
przekaż orchestratorowi pliki, zakres i wyniki walidacji.
Orchestrator przygotowuje import na kopiach i uruchamia końcowy review.
Zgłoś tekst niedostępny lub nieprzetłumaczony; PL==EN wymaga oceny, nie automatycznej zmiany.
