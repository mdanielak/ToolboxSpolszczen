---
name: game-header-pl
description: Kwadratowy header PL — scena rozszerzona do 1:1 w stylu gry (AI) i mała flaga Polski tuż obok tytułu; oryginał zachowany.
---

# game-header-pl

Przed pakowaniem lub samodzielnie przez `$spolszcz-header-jpg`. Agent **sam tworzy pliki**.
Nie potrzebuje ukończonego tłumaczenia.

## Wzorzec wyglądu (zaakceptowany przez użytkownika — Islets)

- Kwadrat 1:1, **cała scena rozszerzona w górę i w dół w identycznym stylu gry** (ten sam rysunek,
  kolory, światło; dodane chmury, wyspy, roślinność pasujące do świata). Brak pasów, ramek, rozmyć i
  twardych krawędzi — wygląda jak oficjalny kwadratowy key art.
- Logo/tytuł i postacie z oryginału: te same litery, kształty i proporcje; tytuł w tym samym miejscu
  względem postaci.
- **Mała flaga Polski tuż po prawej stronie tytułu**, na środku wysokości napisu, wysokość ≈ wysokość
  wielkich liter tytułu, odstęp ≈ 1/3 tej wysokości. Prostokąt 8:5, **biały u góry, czerwony na dole**,
  cienka ciemna obwódka, delikatnie zaokrąglone rogi i lekki cień. Bez napisów „PL”, wstęg, pasków.

## Źródło

Ustal tytuł, znajdź oficjalny header/key art z pełnym tytułem (Steam, strona gry, press kit) lub użyj
pliku od użytkownika. Nie zgaduj AppID ani linków. Dłuższy bok ≥ 600 px, bez watermarku. Oryginał
zapisz bez zmian jako `package/<Tytul>_header.jpeg`.

## Krok 1 — rozszerzenie do kwadratu (AI, tryb główny)

Jeśli środowisko ma narzędzie do generowania/edycji obrazów (Antigravity: wbudowany `image-generator`;
inne środowisko: jego narzędzie obrazów), wyślij oryginał z poleceniem (po angielsku działa najlepiej):

> Extend this image to a 1:1 square by outpainting above and below the existing scene. Keep the exact
> same art style, colours, lighting and line work; continue the sky, clouds, floating islands, terrain
> and foliage naturally so it looks like official square key art. Keep the logo/title and all characters
> exactly as they are — same letters, shapes, proportions and position relative to each other. Do not add
> any text, watermark, border, frame, flag or blur. Output a single square image.

Sprawdź wynik **zanim** pójdziesz dalej: litery tytułu identyczne z oryginałem (żadnych zmienionych
lub nowych liter), postacie nie zdeformowane, brak dodatkowych napisów, brak widocznych szwów.
Przy błędzie popraw prompt i spróbuj ponownie (maks. 3 próby); flagi nie proś AI rysować — generatory
mylą kolejność kolorów, flagę nakłada skrypt.

## Krok 2 — flaga obok tytułu (skrypt, deterministycznie)

Odczytaj z podglądu kwadratu prostokąt samego napisu tytułu (`X0,Y0,X1,Y1` w pikselach) i uruchom:

```bash
"<python z Pillow>" "<toolbox>/.agents/skills/game-header-pl/scripts/create_header.py" \
  --source "work/header/kwadrat_ai.png" --square --original "work/header/oryginal.jpg" \
  --title "Tytuł Gry" --output-dir package --flag-after-title X0,Y0,X1,Y1
```

Flaga staje tuż za tytułem, na środku jego wysokości. Gdy brak miejsca po prawej (np. tytuł przy
krawędzi), podaj pozycję ręcznie: `--flag-at X,Y,H` (lewy górny róg i wysokość flagi). Python: środowisko
z `.agents/workflow.md` (wspólny `.venv` z Pillow) albo projektu; nie instaluj pakietów bez zgody.

## Fallback bez narzędzia obrazów AI

Ten sam skrypt bez `--square`, na zwykłym headerze: cały oryginał na środku, tło z tej samej grafiki
powiększonej i rozmytej, miękkie przejście krawędzi; flaga obok tytułu jak wyżej (współrzędne tytułu
w gotowym kwadracie = współrzędne w oryginale + przesunięcie na środek). Nazwij to „kompozycja
z rozmytym tłem”, nie „generowanie AI”. Poinformuj użytkownika, że wersja AI wygląda lepiej.

## Wynik i kontrola

`package/<Tytul>_header.jpeg` (oryginał) i `package/<Tytul>_header_PL.jpeg` (kwadrat, JPEG q95).
Skrypt nie nadpisuje istniejących plików bez `--overwrite` — nie niszcz ręcznej wersji użytkownika.
**Obejrzyj gotowy obraz** i potwierdź: flaga przy tytule, biały u góry, tytuł nienaruszony, brak szwów.
Nie dodawaj grafik do `GameFiles/` ani do gry. Na końcu podaj źródło, metodę (AI czy rozmyte tło),
wymiary i obie ścieżki; jedna wzmianka w `docs/PAKOWANIE.md` wystarczy.
