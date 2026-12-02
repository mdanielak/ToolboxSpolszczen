---
name: spolszcz-review
description: Końcowy przegląd EN↔PL z propozycjami w REVIEW.md oraz nakładanie zaakceptowanych decyzji użytkownika.
---

# spolszcz-review

Używaj po ukończonym tłumaczeniu i integracji (albo w trybie kalibracji po pierwszych 5–10% gry), zanim wydasz kolejną paczkę, lub samodzielnie przez `$spolszcz-review` dla istniejącego spolszczenia / nałożenia rozstrzygniętych decyzji z poprzedniej rundy.
Celem jest poprawność, naturalność i spójność istniejącego PL, nie ponowny przekład. Nie uruchamiaj ponownie całego tłumaczenia ani pełnego review gotowych partii. Wspólne zasady pracy, zgód i wznowienia określa `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`).

Szablony są względem katalogu skilla: `templates/review_tools.py` (partie, nakładanie, tabele; wspólny dla gier), `templates/review_adapter.py` (adapter formatu gry), `templates/archiwizuj_review.py` (przenoszenie zamkniętych rund do `docs/archiwum/`) i `templates/REVIEW.md` (układ dokumentu).

Nowe review wykonuje subagent `reviewer`. Zapisuje tylko raport i propozycje.

**Tryb kalibracji** (po pierwszych 5–10% tłumaczenia): przejrzyj tylko przekazany zakres ID, tak samo
partiami; w „Wnioskach z review” wypisz dodatkowo **zmiany do glosariusza** (nowe terminy, poprawki
tabeli Postacie) jako propozycje do bramki 1 — glosariusz zmienia orchestrator po akceptacji. Końcowe
review całości wznawia od pierwszej nieprzejrzanej partii, bez ponownego czytania kalibracji.

**Tryb kroczący** (duże gry, po każdej porcji tłumaczenia — patrz `translate`): przejrzyj tylko
przekazany zakres porcji, tak samo partiami. Pozycje `zalecana` zapisuj w zwykłych plikach partii.
Pozycje `do decyzji` zapisuj w osobnym pliku propozycji, w sekcji `## Do decyzji — porcja N`.
Nie zatrzymuj się na rundę użytkownika. Orchestrator (lub `helper`) od razu nakłada pliki z samymi
`zalecana` przez `apply`, **bez zgody użytkownika**, waliduje i archiwizuje rundę. Plik
„do decyzji” zostaje otwarty do rundy użytkownika po końcowym review. W „Wnioskach z review”
wypisz nowe postacie i terminy do glosariusza oraz wzorce błędów dla następnej porcji.
Końcowe review wznawia od pierwszej nieprzejrzanej partii i kończy się zwykłą rundą użytkownika
obejmującą także wszystkie odłożone pliki „do decyzji”.
Formy zwracania się, rodzaj i odmianę postaci sprawdzaj względem tabeli **Postacie** w glosariuszu.
Poza trybem kroczącym etapy 4–5 po decyzji użytkownika (zebranej przez pytanie z opcjami — Antigravity: `ask_question`, Claude Code: `AskUserQuestion` — lub wiadomość) wykonuje orchestrator, ewentualnie subagent `helper` dla
jednoznacznych poprawek. Nie deleguj z reviewera kolejnych agentów.
Przed czytaniem tekstu uruchom `tools/review_tools.py validate`: błędy techniczne
sprawdza skrypt, a model koncentruje się na sensie i spójności. Niepewny kontekst
oznacz do decyzji i podaj ID do sprawdzenia; nie zastępuj low wyższym effort bez zgody.

## 1. Przygotowanie

- Sprawdź dokumentację i stan projektu według `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`) oraz istniejący `docs/REVIEW.md`. Kontynuuj od pierwszej nieprzejrzanej partii; po ukończonym przeglądzie przejdź do rundy użytkownika. Pytania o kontekst wymagają tylko odpowiedzi z dowodem, nie nakładania zmian.
- Nowy projekt: skopiuj `templates/review_tools.py` i `templates/review_adapter.py` do `<projekt>/tools/` i dopasuj **tylko** `review_adapter.py`: `load()` zwraca wiersze `[klucz, EN, PL]`, a `render()` mapę `{ścieżka: bajty}` wszystkich wynikowych plików PL w natywnym formacie, **bez zapisu na dysk**. Wspólny zapis wykonuje narzędzie. `review_tools.py` nie edytuj w projekcie: przy aktualizacji toolboxa podmień go w całości z szablonu. Nie nadpisuj adaptera przykładem JSON.
- Stary projekt (adapter wklejony w `tools/review_tools.py` między `# --- ADAPTER` i `# --- /ADAPTER`): zostaw tę kopię, jeśli działa. Podział jest opcjonalny: skopiuj ją jako `tools/review_tools_stary.py`, podmień `review_tools.py` z szablonu, uruchom `review_tools.py migruj tools/review_tools_stary.py` i porównaj `validate` oraz `batches 100` przed i po. Każda różnica znaczy, że część ogólna starej kopii była zmieniana pod grę: usuń `review_adapter.py`, przywróć starą kopię i zgłoś to w raporcie. Cele muszą już istnieć w projekcie, bez dowiązań. Klucz może się powtarzać — poprawka obejmuje wszystkie wystąpienia, każde sprawdzane względem swojego EN.
- Dopasuj `TOKENS`, `PRINTF`, `TAG_START`, `TAG` i `VOID_TAGS` do składni gry. Domyślnie obsługiwane są m.in. `{name}`, `{0}`, printf, tagi `<b>`/`<color=…>`, samodomykające oraz `br`/`sprite`/`quad`/`img`/`hr`. To nie uniwersalny parser silników; nietypowe tagi lub celowe różnice EN/PL wymagają jawnej reguły adaptera, nie wyłączenia walidacji całości.
- Sprawdź adapter: `table` na pustym REVIEW i jeden `check` na przykładowej propozycji, bez zmiany tłumaczenia. Bez zewnętrznego frameworka testów.
- Utwórz `docs/REVIEW.md` z szablonu. Pliki poza głównym formatem (nazwy obiektów, domyślne napisy UI, EULA, grafiki) przeglądaj na końcu w osobnej partii z ręczną tabelą `Plik / klucz | Oryginał | Jest aktualnie | Nowa propozycja`.

## 2. Czytanie partiami

- Wykonuj pętlę: odczyt partii → analiza EN/PL i kontekstu → zapis propozycji, jeśli są → `check` propozycji i `table` → oznaczenie przejrzanego zakresu → odczyt następnej partii. Partię bez propozycji też odnotuj jako przejrzaną i kontynuuj. Nie kończ tury po jednej lub kilku partiach, walidacji ani zapisie POSTEP.md; stosuj zasady ciągłości pracy z `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`). Po partiach głównych wykonaj pozostałe kontrole zakresu. Pozycje „do decyzji” zbieraj do rundy użytkownika, bez zatrzymywania każdej partii i bez nakładania zmian. Rzeczywistą blokadę lub brak wymaganej zgody zgłoś zgodnie z workflow.
- `review_tools.py batches 100`, potem `show NR` — czytaj po ok. 100 wierszy (tylko PL różne od EN), EN i PL obok siebie. Kolejność: UI/opisy, potem dialogi w kolejności pliku, na końcu pliki dodatkowe.
- Osobno uruchom `review_tools.py completeness`: wypisuje brakujące, puste lub zawierające tylko białe znaki PL oraz identyczne EN/PL jako **kandydatów do ręcznej oceny**. To uzupełnienie partii `batches`, które pomijają puste PL i PL == EN. Nie uznawaj automatycznie nazw własnych za błędy i nie tłumacz ich automatycznie; zweryfikuj kontekst i świadome wyjątki.
- Szukaj: błędów sensu i fałszywych przyjaciół; kalk składni i frazeologii („zgaduję”, „pozwól mi”, „mam na myśli”, „brzmi jak”, „Witam” zamiast „Dzień dobry”, „na darmo” zamiast „na próżno”); nieodmienionych imion; niespójnych form zwracania się postaci do siebie (pan/pani, ty, tytuły) i rodzaju gramatycznego mówiącego; terminów niezgodnych z glosariuszem; komunikacji radiowej i innych utartych formuł; literówek, interpunkcji, cudzysłowów „…”.
- Po wykryciu powtarzalnej kalki przeszukaj cały korpus (grep po PL), a nie tylko bieżącą partię. Nową decyzję terminologiczną dopisz do glosariusza.
- Kontekst sprawdzaj w danych, nie zgaduj: sąsiednie klucze, identyfikator sceny, kod/IL, hierarchia obiektu UI. Napis widoczny tylko w nieużywanym prefabie zmieniaj ostrożnie i sprawdź, czy nie zdubluje innego napisu na tym samym ekranie.
- Nie ruszaj świadomie pozostawionych nazw, grafik wyłączonych przez użytkownika ani wcześniejszych decyzji z REVIEW.md bez nowego powodu.

## 3. Propozycje (bez nakładania)

- Przegląd niczego nie nakłada. Propozycje partii zbieraj w `docs/review-fixNN.json` jako `[klucz, "stary fragment", "nowy fragment", ocena, "powód"]`. Fragment ma być krótki, ale jednoznaczny: musi wystąpić dokładnie raz w każdym wystąpieniu klucza. Powód jest krótki i opcjonalny (zalecany przy „do decyzji”).
- Ocena:
  - `zalecana` — oczywisty błąd: zły sens, gramatyka/odmiana, literówka, niezgodność z glosariuszem lub wcześniejszą decyzją, zepsuty placeholder, kalka zmieniająca sens.
  - `do decyzji` — styl, ton, rejestr, wybór synonimu, dłuższa przeróbka, niepewny kontekst albo zmiana wcześniej świadomie przyjętej formy. W razie wątpliwości wybierz `do decyzji`.
- `review_tools.py check docs/review-fixNN.json` sprawdza fragmenty oraz końcowy wynik całej partii względem **EN**, nie starego PL: liczebności placeholderów, kolejność argumentów bez nazw/numerów oraz domknięcie, zagnieżdżenie i atrybuty tagów. Pozwala naprawić już uszkodzony placeholder/tag. Nie zapisuje plików. Potem `review_tools.py table` — tabele `Oryginał | Jest aktualnie | Propozycja | Ocena` między `<!-- tabela: docs/review-fixNN.json -->` i `<!-- /tabela -->`. Nie przepisuj tabel ręcznie.
- Propozycje kolejnych partii liczone są względem bieżącego PL. Nie proponuj dwóch zmian tego samego fragmentu w różnych partiach; połącz je w jednym wpisie.
- W REVIEW.md odnotuj zakres przejrzanych ID i liczniki. Uwagi zapisuj tylko dla rzeczywistych problemów, bez powtarzania EN/PL i raportów pustych partii. Przy punkcie wznowienia uwzględnij następny zakres i otwarte pytania.
- W końcowej partii dodatkowej sprawdź pozostały EN także w DLL/EXE, zasobach osadzonych i metadanych wskazanych w ANALIZA.md oraz docs/EKSTRAKCJA.md. Powtórz właściwy odczyt statyczny na zintegrowanych kopiach; nie uruchamiaj bibliotek. Zapisz w REVIEW.md plik, metodę/zasób, tekst i kwalifikację (tekst gracza / świadomy wyjątek / techniczny / do sprawdzenia), również zakres niesprawdzony i powód. `completeness` sprawdza tylko dane adaptera; nie zastępuje tej kontroli. Same trafienia `strings` nie dowodzą widoczności napisu w grze, a brak trafień nie potwierdza kompletności. Nowo odkryty tekst zgłoś jako brak zakresu i propozycję uzupełnienia przez extract-text/translate po akceptacji, bez automatycznego patchowania DLL.
- Po ostatniej partii uzupełnij „Podsumowanie”: łączne liczby, lista partii z pozycjami do decyzji i prośba o uwagi.
- Wypełnij też sekcję **„Wnioski z review”** (szablon): wzorce błędów (kategoria, liczba propozycji, 1–2 przykładowe ID, prawdopodobna przyczyna — np. brak terminu w glosariuszu, kalka, brak kontekstu UI, rodzaj mówiącego), czy wzorzec poprawiono w całym korpusie, decyzje terminologiczne dopisane do glosariusza, najsłabsze obszary (UI / dialogi / konkretna postać / pliki dodatkowe) oraz **wnioski ogólne** — błędy językowe niezależne od tej gry, przydatne przy następnych tłumaczeniach (przeniesie je `spolszcz-lekcje`). Zwięźle: punkty, bez cytowania partii. Wtedy zatrzymaj się i poproś użytkownika o ocenę. Tłumaczenie i paczka pozostają bez zmian.

## 4. Runda użytkownika i nakładanie

- Użytkownik ocenia propozycje (np. „przyjmij zalecane, z do decyzji tylko X i Y”, „odrzuć Z”, „zamiast tego: …”). Na pytania o kontekst odpowiadaj konkretnie i z dowodem: gdzie napis jest widoczny (ekran, mechanika, postać, scena), co znaczy oryginał, obecna wersja i 1–3 alternatywy z rekomendacją.
- Decyzje wpisz w plikach fix, zmieniając ocenę: `do decyzji` → `przyjęta`/`odrzucona`; własna wersja użytkownika → `zmieniona` z nowym fragmentem. Zalecane, których użytkownik nie odrzucił, zostają `zalecana`. Gdy użytkownik nie rozstrzygnął pozycji „do decyzji”, dopytaj zbiorczo raz, zamiast nakładać.
- Nałóż każdą w pełni rozstrzygniętą partię: `review_tools.py apply docs/review-fixNN.json` odmawia zapisu PL i REVIEW, jeśli choć jeden wpis ma ocenę `do decyzji`. Nakłada `zalecana`/`przyjęta`/`zmieniona`, pomija `odrzucona` i oznacza tabelę jako nałożoną. Następnie `table`, aktualizacja podsumowania (stan „nałożone”), kontrola formatu i placeholderów oraz `git diff` tłumaczenia.
- `apply` przygotowuje wszystkie pliki PL i znacznik REVIEW przed podmianą; tworzy obok celów trwałe kopie `.<nazwa>.review-*.bak` i wypisuje ich ścieżki. Błąd zapisu lub Ctrl+C uruchamia cofnięcie. Jeśli cofnięcie się nie uda, zachowaj kopie i odzyskaj spójny zestaw PL/REVIEW przed ponowieniem. To nie transakcja odporna na utratę zasilania/SIGKILL — po takim przerwaniu sprawdź komplet plików ręcznie. `table` również zapisuje REVIEW przez plik tymczasowy z backupem.
- Późniejsze uwagi do nałożonych partii: nowa partia „uwagi użytkownika” z wpisami `zmieniona`. W starszej tabeli nie edytuj nałożonego pliku. W uwagach nowej partii wypisz, co celowo zostaje bez zmian. Wersja użytkownika ma pierwszeństwo przed dosłownością oryginału; uczciwie zaznacz tylko istotną różnicę sensu.

- **Archiwizacja po zamkniętej rundzie:** gdy wszystkie tabele rundy są nałożone, skopiuj `templates/archiwizuj_review.py` do `<projekt>/tools/` (jeśli go nie ma) i uruchom `python3 tools/archiwizuj_review.py` (podgląd), potem z `--wykonaj`. Zamknięte sekcje i ich `review-fixNN.json` trafiają do `docs/archiwum/`; w `REVIEW.md` zostają zakres, stan, podsumowanie, „Wnioski z review”, otwarte rundy i tabela „Archiwum review” z **następnym numerem pliku propozycji** (numeracja jest wspólna z archiwum — nie zaczynaj od 01). Archiwum nie czytaj przy wznowieniu ani ocenie; sięgaj tylko po konkretne ID.

## 5. Nowa wersja

- Po nałożeniu decyzji przebuduj integrację na kopiach i paczkę zgodnie z `package` jako nowy numer RC; nie nadpisuj istniejącego wydania bez polecenia. Porównaj patche z poprzednią wersją: zmienić się powinny wyłącznie pliki zawierające poprawiony tekst (i ich katalogi/sumy).
- Potwierdź obecność nowych tekstów w zasobach odtworzonych z patchy paczki (i brak starych), a nie tylko w plikach źródłowych PL. Powtórz jeden install/uninstall na kopii z prawidłowymi identyfikatorami gry (AppID/build z rzeczywistego manifestu).
- Po wydaniu poprawionej paczki zakończ rundę review punktem w `docs/POSTEP.md` według `.agents/workflow.md` (lub `.codex/workflow.md`, `.claude/workflow.md`); uwzględnij zakres przyjętych zmian i zaktualizuj opis paczki.
