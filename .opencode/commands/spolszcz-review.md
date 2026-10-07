---
description: Przejrzyj istniejące spolszczenie — propozycje w REVIEW.md, nałożenie po akceptacji, nowa paczka
agent: localizer
subagent: false
---
Załaduj review-text. Znajdź projekt PolishTranslation w katalogu gry; przeczytaj ANALIZA.md, glossary, docs/POSTEP.md, docs/REVIEW.md (jeśli istnieje) i git status/diff. Wybierz etap:
- brak REVIEW.md lub nieukończone partie: czytaj i zapisuj propozycje (zalecana / do decyzji) od następnej partii, bez nakładania na tłumaczenie i bez pytań o każdą partię; po ostatniej uzupełnij podsumowanie i poproś o ocenę;
- przegląd ukończony, a argumenty zawierają decyzje lub uwagi użytkownika: wpisz oceny, nałóż przyjęte poprawki (review_tools.py apply), następnie załaduj package, zbuduj nowy numer RC na kopiach, sprawdź nowe teksty w zasobach z paczki i zaktualizuj docs/POSTEP.md;
- pytania o kontekst: odpowiedz z dowodem, bez zmiany tekstu.
Pracuj sam, sekwencyjnie, obecnym modelem. Nie instaluj w grze i nie pushuj bez polecenia. Zakres, decyzje lub uwagi: $ARGUMENTS
