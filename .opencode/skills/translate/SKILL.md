---
name: translate
description: Przetłumacz tekst gry EN→PL sekwencyjnie jednym modelem.
---

# translate

Pracuj sam w bieżącej sesji i tym samym modelem. Nie twórz subagentów ani równoległych tłumaczy. Czytaj translation/glossary.md. Tłumacz naturalnie, z uwzględnieniem kontekstu i głosu postaci. Zachowaj klucze, ID, strukturę, placeholdery, tagi i escape sequences. Duże pliki obrabiaj partiami; zakończ i zapisz jedną partię przed następną. W docs/POSTEP.md zapisuj dokładny plik i ostatni przetłumaczony ID/zakres; nie używaj samego numeru linii jeśli struktura się zmienia. Niepewności zapisuj w docs/UWAGI.md. Krótko sprawdź parse/format i placeholdery zmienianej partii; bez frameworka testów. Po tłumaczeniu przygotuj import na kopiach w projekcie, obejrzyj diff i commituj wyłącznie własne pliki. Zgłoś tekst niedostępny lub nieprzetłumaczony.
