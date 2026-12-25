# Typowe błędy tłumaczenia EN→PL (z review poprzednich gier)

Uzupełnia `spolszcz-lekcje` na podstawie sekcji „Wnioski z review” w `docs/REVIEW.md` projektów.
Tylko wzorce niezależne od gry. Format: wzorzec — poprawnie — źródło / liczba gier.

## Kalki i frazeologia

- Wybór pozornie oczywistego znaczenia słowa wieloznacznego — sprawdź sens całej repliki, zawód rozmówcy i przedmiot rozmowy, szczególnie przy idiomach i regionalizmach — 1 gra

- Różne tłumaczenia tej samej repliki w równoległych wariantach nagrania — po poprawieniu idiomu wyszukaj repliki w innych wariantach sceny i sprawdź ich kontekst — 1 gra

- „zgaduję” (I guess) — „chyba”, „pewnie”, „no to…” — wyjściowa lista toolboxa (+ Chrono Trigger)
- „pozwól mi” (let me) — „daj, że…”, „zaraz…”, „sprawdzę” — wyjściowa lista
- „mam na myśli” (I mean) — „to znaczy”, „chodzi mi o to, że” — wyjściowa lista
- „brzmi jak” (sounds like) — „wygląda na to, że”, „zapowiada się” — wyjściowa lista
- „Witam” jako powitanie postaci — „Dzień dobry”, „Cześć” wg rejestru — wyjściowa lista
- „na darmo” (in vain) — „na próżno” — wyjściowa lista
- Wstawienie `\n ` zamiast `\` w silnikach używających `\` jako łamania wiersza (powoduje widoczną literę `n` w grze) — Chrono Trigger

## Gramatyka i spójność

- Nieodmienione imiona i nazwy własne — odmieniaj wg glosariusza (np. „Hugona”) — wyjściowa lista
- Przyimek wymuszający przypadek zależny przed nieodmiennym tagiem imienia (`<NAME_*>`) — omijaj przyimek lub użyj formy w mianowniku — Chrono Trigger
- Niespójna forma zwracania się postaci (ty / pan / pani) między scenami — ustal w glosariuszu — wyjściowa lista
- Rodzaj gramatyczny mówiącego niezgodny z postacią — sprawdzaj kontekst sceny — wyjściowa lista (+ Final Fantasy IV 3D)
- Angielskie cudzysłowy "…" w PL — „…” (warto sprawdzać proste `"` automatycznie po tłumaczeniu, z pominięciem par sklejanych komunikatów) — wyjściowa lista (+ Legend of Grimrock 2)
- „niesamowicie” jako fałszywy przyjaciel dla *eerie* w kontekście grozy/zbrodni — „upiornie”, „nieswojo”, „przerażająco” — Murders on the Yangtze River
- Liczba mnoga rzeczowników niepoliczalnych (np. *ashes* → „popioły” zamiast „popiół”, gdy chodzi o popiół z papieru) — Murders on the Yangtze River
- Pozostawione bez przekładu pojedyncze zdania/opcje `PL == EN` w dużym korpusie — zawsze uruchamiaj `review_tools.py completeness` przed wydaniem — Murders on the Yangtze River
- Kalki konstrukcji ilościowych („bez dość X” dla *without enough X*, „z N więcej X” dla *with N more X*) — „nie zabrałeś dość X”, „z +N X” / „z N dodatkowymi X” — UFO 50
- Pomylenie/przesunięcie kwestii między sąsiednimi kluczami w długiej serii podobnych linii cutscenki — sprawdzaj dokładnie treść EN każdego klucza przy wklejaniu — UFO 50
- Nazwy kluczowych przedmiotów fabularnych z imionami obcymi (np. *Noah's Lute*) bez ustalonej polskiej odmiany w glosariuszu — wpisuj od razu pełną formę dopełniaczową (np. „Lutnia Noego”), aby uniknąć wahań w dalszych rozdziałach — Final Fantasy III (3D Remake)
- Przeoczenie powtarzalnych fraz w dalszych rozdziałach po poprawce w kalibracji — po kalibracji przeszukuj cały korpus pod kątem poprawionej frazy — Final Fantasy III (3D Remake)
- Warianty i synonimy terminów z glosariusza w długich aktach (np. inne tłumaczenie nazwy własnej lub mechaniki niż ustalone, albo dosłowne tłumaczenie nazwy lokacji będącej zwykłym słowem) — przy review i po zmianach glosariusza sprawdzaj cały korpus grepem pod kątem konkurencyjnych form oraz wszystkich kopii powtarzających się scen — Chained Echoes (+ Mindcop, Final Fantasy IV 3D), łącznie 4 gry
- Odwrócenie dopełnienia i narzędnika w metaforze/zdaniu (np. „karmiąc X paszczą Y” zamiast „karmiąc X-ami paszczę Y”) — przy poetyckich lub złożonych konstrukcjach weryfikuj role składniowe rzeczowników wobec EN — Final Fantasy IV (3D Remake)
- Dryf płci i rejestru (`pan`/`pani` ↔ `ty`) w drugich połowach długich bloków w płaskim słowniku bez kolumny mówcy — przypisuj przedziały ID do par mówca↔rozmówca i weryfikuj końcówki 1./2. osoby skryptem — Mindcop
- Kopiowanie powtarzalnych kwestii szablonowych (np. okazywanie dowodów, formuły aresztowania) bez dostosowania rodzaju gramatycznego i formy grzecznościowej do adresata — sprawdzaj wystąpienia w kontekście każdego NPC — Mindcop
- Niesprawdzone ciągi tekstowe zahardkodowane bezpośrednio w kodzie/skryptach poza główną tabelą tłumaczeń — po ukończeniu korpusu wykonuj statyczną inspekcję zasobów pod kątem pozostałych napisów gracza — Mindcop
- W opisach mechaniki porównuj warunek, moment aktywacji, skutek i wartości w równoległych opisach. Rozróżniaj zmianę tempa od zmiany czasu trwania — 2 gry
- Przy zaimkach i pokrewieństwie zestawiaj kwestię z opisem uczestników sceny — Ender Magnolia
- Zdanie sklejane z etykiet, wartości i klawiszy, które jest poprawne tylko we fragmentach — odczytaj wynik jako całość, sprawdź składnię i odstępy na granicach — 3 gry
