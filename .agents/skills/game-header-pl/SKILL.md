---
name: game-header-pl
description: Znajdź header gry, zachowaj oryginalny JPEG i wykonaj kwadratową grafikę PL z flagą także bez generatora obrazów AI.
---

# game-header-pl

Przed pakowaniem lub samodzielnie przez `$spolszcz-header-jpg`. Agent **ma sam tworzyć pliki**, a nie zatrzymywać się na braku wbudowanego generatora obrazów. Nie potrzebuje ukończonego tłumaczenia.

## Źródło

Ustal tytuł gry, wyszukaj oficjalny header/key art z pełnym tytułem (strona gry, press kit, Steam), zweryfikuj źródło i faktyczny URL. Możesz również użyć podanego przez użytkownika pliku, np. `<Gra>_header.jpeg`. Nie zgaduj AppID ani linków. Preferuj obraz z dłuższym bokiem ≥800 px (minimum 500 px), bez watermarku. Oryginał zachowaj bez modyfikacji kompozycji jako `package/TytulGry_header.jpeg`.

## Kwadrat i flaga — wykonuj, nie odmawiaj

1. Sprawdź wzrokowo, czy bezpieczny kwadratowy kadr **nie ucina tytułu, logo ani postaci**. Jeśli jest bezpieczny, można go wykorzystać. Gdy nie masz pewności, **zachowaj 100% oryginalnej grafiki i dopełnij płótno do kwadratu** — to wariant domyślny.
2. Jeśli dostępne jest prawdziwe narzędzie edycji obrazów AI (np. wbudowany subagent `image-generator` w Antigravity), spróbuj zachować obszar oryginału pikselowo i rozszerzyć wyłącznie tło. Nie traktuj zwykłego modelu tekstowego jako generatora. Nie wymagaj jednak AI do ukończenia zadania.
3. **Zawsze dostępny fallback:** uruchom dołączony `scripts/create_header.py` (Pillow) na pobranej grafice. Skrypt zachowuje cały oryginał w środku bez deformacji i komponuje proceduralne tło z palety obrazu (nie rozmywa/nie odbija oryginału). Dodaje prostokątną flagę Polski 8:5, biały pas nad czerwonym, szerokość około 10% gotowego kwadratu; umieszcza ją w dopełnionym marginesie, dzięki czemu nie zakrywa loga. To **lokalna kompozycja**, nie nazywaj jej „dogenerowaniem AI”.
4. Użyj środowiska Python z Pillow, o którym mówi `.agents/workflow.md` (lub `.codex/workflow.md`), albo istniejącego środowiska projektu. Nie instaluj pakietów w systemie lub we wspólnym venv bez uprawnienia. Typowo:

```bash
"<toolbox>/.venv/bin/python" "<toolbox>/.agents/skills/game-header-pl/scripts/create_header.py" --source "work/header/zrodlo.jpg" --title "Tytuł Gry" --output-dir "package"
```

Na Windows odpowiednio `Scripts/python.exe`. Gdy skill jest zainstalowany lokalnie, skrypt jest też w `<gra>/.agents/skills/game-header-pl/scripts/`. Flaga w górnym marginesie może być po lewej (`--flag-side left`) lub prawej (`--flag-side right`, domyślnie); dobierz stronę po obejrzeniu podglądu, możliwie blisko tytułu. Jeśli grafika nadaje się do bezpiecznego kadru, można przygotować kadr oddzielnie i przekazać go jako źródło do skryptu, nie ryzykuj automatycznego ucięcia loga. Nie zmieniaj liter tytułu.

Wyniki: `package/TytulGry_header.jpeg` i `package/TytulGry_header_PL.jpeg`. Skrypt sam zapisuje oba JPEG w RGB, z prawdziwym wymiarem PL 1:1, w jakości 95. Nie nadpisuj zastanych wyników bez jawnego `--overwrite`; nie niszcz ręcznej wersji użytkownika. Obejrzyj gotową grafikę, jeśli masz narzędzie podglądu; nie przedstawiaj kontroli wymiarów jako oceny estetycznej.

## Przebieg

Nie wymagaj potwierdzenia między krokami. Jeśli brak dostępu do zewnętrznego wyszukiwania, wykorzystaj istniejący header w repo/projekcie lub wskazany przez użytkownika; jeśli go nie ma, zgłoś brak **źródłowego obrazu**, a nie brak generatora. Nie dodawaj grafik do `GameFiles/` ani do samej gry. Projekt zakłada uzyskane uprawnienia do prac lokalizacyjnych; nie prowadź ponownego audytu licencji przy przygotowaniu grafik, zachowuj istniejące wymagane oznaczenia i nie sugeruj oficjalnego poparcia wydawcy.

Na końcu krótko podaj źródło, wymiary oryginału i PL oraz obie ścieżki. Możesz umieścić jedną wzmiankę w istniejącym `docs/PAKOWANIE.md`, bez osobnych dzienników.
