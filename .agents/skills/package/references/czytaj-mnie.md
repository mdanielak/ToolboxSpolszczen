# CZYTAJ_MNIE — zasady wypełniania szablonu

Szablon: `../templates/CZYTAJ_MNIE.txt` (jeden dla instalatora kopiującego i dla BepInEx).
Gotowy plik trafia do paczki jako `CZYTAJ_MNIE.txt`; budowa odrzuca plik z pozostawionym `{{`.

## Zasady ogólne

1. **Opisuj tylko rzeczywiste działanie** tej paczki i tylko wykonane testy. Nie zakładaj, że
   instalator działa na Steam Decku, że gra działa na GOG/Epic ani że coś przetestowano.
2. Każde pole `{{…}}` zastąp potwierdzoną informacją albo usuń całą linię (punkt listy, zdanie).
   Nie zostawiaj pustych punktów ani podwójnych pustych linii. Numerację kroków popraw po usunięciu.
3. Pisz dla gracza: krótko, bez żargonu (nie: payload, hook, typetree, snapshot, slot, operacja).
   Polskie cudzysłowy „…”, myślnik —. Zwykły tekst (bez Markdown: bez `#`, `**`, `` ` ``) —
   gracz czyta plik w Notatniku. Wiersze do ok. 76 znaków.
4. Bez powtórzeń: informacja o GOG/Epic występuje **raz**, w „Znane ograniczenia/decyzje”.
5. Nazwa sekcji brzmi dokładnie „Znane ograniczenia/decyzje”.
6. Wydanie RC/beta: pole `{{WYDANIE_TESTOWE}}` — bez wymyślania konkretnych błędów.
7. Plik kończy się **dokładnie** stopką (bez zmian, także bez dopisków po niej):

   ```
   -----
   Autor: Brodacz. Spolszczenie powstało przy użyciu AI.
   ```

## Pola

| pole | co wpisać |
|---|---|
| `{{TYTUŁ_GRY}}` | oficjalny tytuł gry |
| `{{WERSJA_SPOLSZCZENIA}}` | np. `1.0.0` albo `1.0.0-rc2` |
| `{{OPIS_GRY}}` | maks. 2 zdania po polsku: gatunek i fabuła/rozgrywka. Bez faktów, których nie sprawdzono |
| `{{ZAKRES_TŁUMACZENIA}}` | tylko faktycznie przetłumaczone, np. „Pełne tłumaczenie: dialogi, menu, opisy przedmiotów i samouczki.” Nieprzetłumaczone elementy → „Znane ograniczenia/decyzje” |
| `{{POLSKIE_ZNAKI}}` | np. „Polskie znaki we wszystkich czcionkach gry.” — tylko jeśli fonty były poprawiane |
| `{{DLC_LUB_DODATKI}}` | np. „Obejmuje dodatek X.” — tylko jeśli dotyczy |
| `{{JĘZYK_W_GRZE}}` | np. „Polski zastępuje język angielski — nic nie trzeba wybierać.” / „W opcjach gry wybierz język Polski.” |
| `{{SKLEP}}`, `{{WERSJA_GRY}}` | np. `Steam`, `wersja 1.2.3 (build 14582011)` — ta, na której zbudowano i sprawdzono paczkę |
| `{{PLATFORMA}}` | np. `, Windows 64-bit` — usuń, gdy nieistotne |
| `{{WYDANIE_TESTOWE}}` | RC/beta: „To wydanie testowe — mogą się zdarzyć błędy w tłumaczeniu lub działaniu.” Wydanie końcowe: usuń linię |
| `{{URUCHOMIENIE_I_JĘZYK}}` | „Uruchom grę.” + ewentualnie, jak włączyć polski; ten sam tekst w obu sekcjach instalacji |
| `{{LINUX_WARIANT}}` | `STEAM DECK / LINUX (wersja Windows gry przez Proton)` albo `LINUX (natywna wersja gry)`. Gra ma obie: dwie sekcje albo jedna z wyjaśnieniem w kroku 3. Paczka tylko dla Windows bez sprawdzonego Protona: usuń całą sekcję i dopisz ograniczenie |
| `{{OPCJE_URUCHAMIANIA}}` | patrz niżej; gdy niepotrzebne — usuń krok i przenumeruj |
| `{{ODINSTALOWANIE_DODATKOWO}}` | BepInEx + opcje uruchamiania: „Na Steam Decku / Linuksie usuń też opcje uruchamiania dodane przy instalacji.” Inaczej usuń |
| `{{PO_AKTUALIZACJI_GRY}}` | instalator kopiujący (pliki gry): „Aktualizacja gry może przywrócić angielskie pliki — wtedy uruchom instalator ponownie.” BepInEx: „Aktualizacja gry zwykle nie usuwa spolszczenia. Jeśli po aktualizacji teksty są po angielsku lub gra się nie uruchamia, poczekaj na nową wersję spolszczenia.” |
| `{{OGRANICZENIE_LUB_DECYZJA}}` | rzeczywiste ograniczenia i świadome decyzje (nieprzetłumaczone grafiki, zastąpiony język angielski, niesprawdzona platforma, zgodność z buildem). Jeden punkt na sprawę; brak — usuń punkt |
| `{{GOG_EPIC}}` | instalator kopiujący: „Wersje GOG i Epic Games Store nie były testowane — spolszczenie może na nich w ogóle nie działać.” BepInEx: „Wersje GOG i Epic Games Store nie były testowane — spolszczenie działa jako mod, więc najpewniej zadziała, ale nie jest to sprawdzone.” Testowane w GOG/Epic: napisz, która wersja działa |
| `{{ROZWIĄZANIE_JĘZYK}}` | np. „sprawdź, czy w opcjach wybrany jest język angielski (zastąpiony polskim), i uruchom instalator ponownie.” |
| `{{OSTRZEŻENIE_O_WERSJI}}` | tylko gdy config ma `version_check`: „Instalator ostrzega o innej wersji gry: możesz kontynuować, ale część spolszczenia może nie działać; najlepiej poczekaj na nową wersję spolszczenia.” Inaczej usuń punkt |
| `{{LOG_DODATKOWY}}` | BepInEx: „ oraz plik BepInEx/LogOutput.log z folderu gry”. Inaczej usuń pole |
| `{{KOMPONENTY}}` | tylko dołączone: „Zawiera BepInEx {{wersja}} (licencja LGPL-2.1).”, „Czcionka X — licencja SIL Open Font License 1.1.” Brak — usuń |

## Opcje uruchamiania (krok 3 sekcji Linux)

* Instalator kopiujący (pliki gry): zwykle niepotrzebne — usuń krok.
* BepInEx, wersja Windows przez Proton:

  ```
  3. W Steam: prawy przycisk na grze → Właściwości → Opcje uruchamiania, wpisz:
     WINEDLLOVERRIDES="winhttp=n,b" %command%
  ```
* BepInEx, natywny Linux (sprawdź skrypt dołączonego runtime'u):

  ```
  3. W Steam: prawy przycisk na grze → Właściwości → Opcje uruchamiania, wpisz:
     ./run_bepinex.sh %command%
  ```

## Kontrola przed budową

- brak `{{`, brak Markdown, wszystkie numeracje ciągłe;
- nazwy plików zgodne z paczką (`instaluj.bat`, `instaluj.sh`, `odinstaluj.bat`, `odinstaluj.sh`);
- wersja gry i sklep zgodne z `docs/PAKOWANIE.md`; ograniczenia zgodne z `docs/REVIEW.md`/`POSTEP.md`;
- ostatnie dwie linie to stopka.
