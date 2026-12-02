---
name: translate
description: Przetłumacz tekst gry EN→PL sekwencyjnie jednym modelem.
---

# translate

Czytaj translation/glossary.md, zaakceptowaną próbkę oraz `references/typowe-bledy.md` (błędy
wyłapane w review poprzednich gier — unikaj ich od pierwszej partii). Tłumaczenie wykonuje
jeden subagent `translator`, zachowujący ciągłą sesję dla całego zakresu (patrz workflow providera;
wyjątek: duże gry, niżej).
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

## Duże gry (`rozmiar` → `tryb: duża gra`)

Przed kalibracją orchestrator uruchamia `tools/review_tools.py rozmiar` (próg i wielkość porcji
liczy skrypt ze słów EN, nie z liczby wpisów). Stara kopia bez tej podkomendy: uruchom szablon ze
skilla `spolszcz-review` z adapterem projektu —
`python <skill>/templates/review_tools.py rozmiar tools/review_tools.py`. Gdy wynik to
**`tryb: duża gra`**, tłumacz resztę gry **porcjami**. Porcja to rozdział lub akt gry, a gdy gra
ich nie ma — zakres o wielkości podanej przez `rozmiar`, w kolejności plików. Orchestrator zapisuje
wynik `rozmiar` i granice porcji w `docs/POSTEP.md`. Kalibracja i bramka 1 działają bez zmian.

Po każdej porcji:
1. Translator kończy porcję walidacją `tools/review_tools.py validate 20 PIERWSZE_ID OSTATNIE_ID`
   całego jej zakresu i oddaje wynik.
   Sesję translatora orchestrator zamyka.
2. `reviewer` przegląda tylko tę porcję (`spolszcz-review`, **tryb kroczący**). Poprawki nakłada
   orchestrator **bez pytania użytkownika**. Pozycje „do decyzji” czekają na rundę końcowego review.
3. Orchestrator dopisuje nowe postacie i terminy z „Wniosków z review” do `translation/glossary.md`.
   Po nałożeniu archiwizuje rundę (`tools/archiwizuj_review.py --wykonaj`).
4. Nowa sesja `translator` dostaje następną porcję oraz: glosariusz, sekcję „Wnioski z review”
   z `docs/REVIEW.md`, punkt wznowienia z `docs/POSTEP.md` i ostatnią scenę poprzedniej porcji
   jako kontekst (bez ponownego tłumaczenia).

Po ostatniej porcji zwykłe końcowe review (z rundą użytkownika i jego zgodą) obejmuje ostatnią
porcję, kontrole dodatkowe oraz wszystkie odłożone pozycje „do decyzji”.
