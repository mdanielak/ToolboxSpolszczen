---
name: translate
description: Przetłumacz tekst gry EN→PL sekwencyjnie jednym modelem.
---

# translate

Pracuj sam w bieżącej sesji i tym samym modelem. Nie twórz subagentów ani równoległych tłumaczy. Czytaj translation/glossary.md. Tłumacz naturalnie, z uwzględnieniem kontekstu i głosu postaci. Zachowaj klucze, ID, strukturę, placeholdery, tagi i escape sequences. Duże pliki obrabiaj partiami; zakończ i zapisz jedną partię przed następną. Nie zapisuj raportu każdej partii w POSTEP ani w innym pliku. Podczas tłumaczenia zapisuj krótki docs/POSTEP.md tylko przed przerwaniem pracy lub zmianą kontekstu: dokładny plik, następny ID/zakres, istotne nierozstrzygnięte kwestie i stan akceptacji próbki/fontu; nie używaj samego numeru linii, jeśli struktura się zmienia. Dodatkowy zapis wykonaj po utworzeniu pierwszej paczki RC i pierwszej pełnej paczki, zgodnie z package — nie po każdej przebudowie. Po akceptacji próbki/fontu pracuj do końca bez pytań o kolejne partie. Respektuj wymagane uprawnienia i zatrzymuj się tylko przy rzeczywistej blokadzie lub nowej decyzji. Krótko sprawdź parse/format i placeholdery zmienianej partii; bez frameworka testów. Po tłumaczeniu przygotuj import na kopiach w projekcie, obejrzyj diff i commituj wyłącznie własne pliki. Zgłoś tekst niedostępny lub nieprzetłumaczony.
