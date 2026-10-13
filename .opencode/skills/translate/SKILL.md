---
name: translate
description: Przetłumacz tekst gry EN→PL sekwencyjnie jednym modelem.
---

# translate

Czytaj translation/glossary.md. Tłumacz naturalnie, z uwzględnieniem kontekstu i głosu postaci. Zachowaj klucze, ID, strukturę, placeholdery, tagi i escape sequences.

Pracuj sekwencyjnie jednym modelem. Duże pliki obrabiaj partiami: zakończ, sprawdź parse/format i placeholdery oraz zapisz jedną partię, po czym od razu odczytaj i tłumacz następną. Powtarzaj do końca zleconego zakresu, bez odpowiedzi końcowej ani prośby o „kontynuuj” między partiami. Po ostatniej partii przejdź do importu na kopiach, jeśli obejmuje go zlecenie i zgody. Zasady ciągłości pracy, wymaganych akceptacji próbki/fontu, blokad, wznowienia i zapisu POSTEP.md określa localizer.

Po tłumaczeniu przygotuj import na kopiach w projekcie i obejrzyj diff. Zgłoś tekst niedostępny lub nieprzetłumaczony.
