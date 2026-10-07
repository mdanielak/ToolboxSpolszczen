---
name: review-text
description: Przejrzyj gotowe tłumaczenie EN↔PL partiami, zapisz propozycje (zalecane / do decyzji) z tabelą przed/po w docs/REVIEW.md, nałóż po akceptacji użytkownika i zbuduj nową wersję paczki; wzorzec Bloomtown.
---

# review-text

Używaj po ukończonym tłumaczeniu i integracji, zanim wydasz kolejną paczkę. Celem jest poprawność, naturalność i spójność istniejącego PL, nie ponowny przekład. Pracuj sam, sekwencyjnie, obecnym modelem; nie deleguj czytania ani poprawek. Respektuj zgody sesji; review nie jest zgodą na instalację w grze, commit ani push.

Szablony są względem katalogu skilla: `templates/review_tools.py` (partie, nakładanie, tabele) i `templates/REVIEW.md` (układ dokumentu).

## 1. Przygotowanie

- Przeczytaj `ANALIZA.md`, `translation/glossary.md`, `docs/POSTEP.md`, istniejący `docs/REVIEW.md` i `git status`/`git diff`. Istniejące partie i decyzje użytkownika z REVIEW.md obowiązują; kontynuuj od pierwszej nieprzejrzanej partii.
- Skopiuj `templates/review_tools.py` do `<projekt>/tools/` (jeśli go nie ma) i dopasuj wyłącznie sekcję ADAPTER: `load()` zwraca wiersze `[klucz, EN, PL]` z natywnych plików projektu, `save()` zapisuje PL w tym samym formacie, `TOKENS` obejmuje placeholdery i tagi gry. Klucz może wystąpić w kilku miejscach (np. tabela UI i cutscenki) — poprawka obejmuje wszystkie wystąpienia.
- Sprawdź adapter: `table` na pustym REVIEW i jeden `check` na przykładowej propozycji, bez zmiany tłumaczenia. Bez frameworka testów.
- Utwórz `docs/REVIEW.md` z szablonu. Pliki poza głównym formatem (nazwy obiektów, domyślne napisy UI, EULA, grafiki) przeglądaj na końcu w osobnej partii z ręczną tabelą `Plik / klucz | Oryginał | Jest aktualnie | Nowa propozycja`.

## 2. Czytanie partiami

- `review_tools.py batches 100`, potem `show NR` — czytaj po ok. 100 wierszy (tylko PL różne od EN), EN i PL obok siebie. Kolejność: UI/opisy, potem dialogi w kolejności pliku, na końcu pliki dodatkowe.
- Szukaj: błędów sensu i fałszywych przyjaciół; kalk składni i frazeologii („zgaduję”, „pozwól mi”, „mam na myśli”, „brzmi jak”, „Witam” zamiast „Dzień dobry”, „na darmo” zamiast „na próżno”); nieodmienionych imion; niespójnych form zwracania się postaci do siebie (pan/pani, ty, tytuły) i rodzaju gramatycznego mówiącego; terminów niezgodnych z glosariuszem; komunikacji radiowej i innych utartych formuł; literówek, interpunkcji, cudzysłowów „…”.
- Po wykryciu powtarzalnej kalki przeszukaj cały korpus (grep po PL), a nie tylko bieżącą partię. Nową decyzję terminologiczną dopisz do glosariusza.
- Kontekst sprawdzaj w danych, nie zgaduj: sąsiednie klucze, identyfikator sceny, kod/IL, hierarchia obiektu UI. Napis widoczny tylko w nieużywanym prefabie zmieniaj ostrożnie i sprawdź, czy nie zdubluje innego napisu na tym samym ekranie.
- Nie ruszaj świadomie pozostawionych nazw, grafik wyłączonych przez użytkownika ani wcześniejszych decyzji z REVIEW.md bez nowego powodu.

## 3. Propozycje (bez nakładania)

- Przegląd niczego nie nakłada. Propozycje partii zbieraj w `docs/review-fixNN.json` jako `[klucz, "stary fragment", "nowy fragment", ocena, "powód"]`. Fragment ma być krótki, ale jednoznaczny: musi wystąpić dokładnie raz w każdym wystąpieniu klucza. Powód jest krótki i opcjonalny (zalecany przy „do decyzji”).
- Ocena:
  - `zalecana` — oczywisty błąd: zły sens, gramatyka/odmiana, literówka, niezgodność z glosariuszem lub wcześniejszą decyzją, zepsuty placeholder, kalka zmieniająca sens.
  - `do decyzji` — styl, ton, rejestr, wybór synonimu, dłuższa przeróbka, niepewny kontekst albo zmiana wcześniej świadomie przyjętej formy. W razie wątpliwości wybierz `do decyzji`.
- `review_tools.py check docs/review-fixNN.json` sprawdza fragmenty i placeholdery bez zapisu. Potem `review_tools.py table` — tabele `Oryginał | Jest aktualnie | Propozycja | Ocena` między `<!-- tabela: docs/review-fixNN.json -->` i `<!-- /tabela -->`. Nie przepisuj tabel ręcznie.
- Propozycje kolejnych partii liczone są względem bieżącego PL. Nie proponuj dwóch zmian tego samego fragmentu w różnych partiach; połącz je w jednym wpisie.
- W REVIEW.md dla każdej partii dopisz 2–5 punktów „Uwagi” i wiersz podsumowania (liczba zalecanych i do decyzji, stan „propozycje”). Bez dziennika sesji i osobnych raportów. W `docs/POSTEP.md` zapisuj tylko punkt wznowienia: ostatnia partia, następny numer, otwarte pytania.
- Po ostatniej partii uzupełnij „Podsumowanie”: łączne liczby, lista partii z pozycjami do decyzji i prośba o uwagi. Wtedy zatrzymaj się i poproś użytkownika o ocenę. Tłumaczenie i paczka pozostają bez zmian.

## 4. Runda użytkownika i nakładanie

- Użytkownik ocenia propozycje (np. „przyjmij zalecane, z do decyzji tylko X i Y”, „odrzuć Z”, „zamiast tego: …”). Na pytania o kontekst odpowiadaj konkretnie i z dowodem: gdzie napis jest widoczny (ekran, mechanika, postać, scena), co znaczy oryginał, obecna wersja i 1–3 alternatywy z rekomendacją.
- Decyzje wpisz w plikach fix, zmieniając ocenę: `do decyzji` → `przyjęta`/`odrzucona`; własna wersja użytkownika → `zmieniona` z nowym fragmentem. Zalecane, których użytkownik nie odrzucił, zostają `zalecana`. Gdy użytkownik nie rozstrzygnął pozycji „do decyzji”, dopytaj zbiorczo raz, zamiast nakładać.
- Nałóż każdą partię: `review_tools.py apply docs/review-fixNN.json` nakłada `zalecana`/`przyjęta`/`zmieniona`, pomija resztę i oznacza tabelę jako nałożoną. Następnie `table`, aktualizacja podsumowania (stan „nałożone”), kontrola formatu i placeholderów, `git diff` tłumaczenia, commit tylko plików projektu (jeśli jest zgoda).
- Późniejsze uwagi do nałożonych partii: nowa partia „uwagi użytkownika” z wpisami `zmieniona`. W starszej tabeli nie edytuj nałożonego pliku. W uwagach nowej partii wypisz, co celowo zostaje bez zmian. Wersja użytkownika ma pierwszeństwo przed dosłownością oryginału; uczciwie zaznacz tylko istotną różnicę sensu.

## 5. Nowa wersja

- Po nałożeniu decyzji przebuduj integrację na kopiach i paczkę zgodnie z `package` jako nowy numer RC; nie nadpisuj istniejącego wydania bez polecenia. Porównaj patche z poprzednią wersją: zmienić się powinny wyłącznie pliki zawierające poprawiony tekst (i ich katalogi/sumy).
- Potwierdź obecność nowych tekstów w zasobach odtworzonych z patchy paczki (i brak starych), a nie tylko w plikach źródłowych PL. Powtórz jeden install/uninstall na kopii z prawidłowymi identyfikatorami gry (AppID/build z rzeczywistego manifestu).
- Zaktualizuj `docs/POSTEP.md` (wersja, ścieżka, zakres zmian, faktyczne testy, ograniczenia, następny krok) i opis paczki. Nie deklaruj testu w grze, jeśli go nie wykonano.
