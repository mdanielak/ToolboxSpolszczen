---
name: translate
description: Przetłumacz tekst gry EN→PL sekwencyjnie jednym modelem.
---

# translate

Czytaj translation/glossary.md oraz zaakceptowaną próbkę. Tłumaczenie wykonuje
jeden subagent `translator`, zachowujący ciągłą sesję (`conversationId`) dla całego zakresu.
Tłumacz naturalnie, z uwzględnieniem kontekstu i głosu postaci. Zachowaj klucze,
ID, strukturę, placeholdery, tagi i escape sequences.

Pracuj sekwencyjnie jednym modelem. Duże pliki obrabiaj partiami: zakończ,
sprawdź parse/format i placeholdery oraz zapisz jedną partię, po czym od razu
czytaj i tłumacz następną. Powtarzaj do końca zakresu bez kończenia tury między
partiami. Zgody, wznowienie i zapis POSTEP.md określa `.agents/workflow.md` (lub `.codex/workflow.md`).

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
