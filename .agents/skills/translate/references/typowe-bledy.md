# Typowe błędy tłumaczenia EN→PL (z review poprzednich gier)

Uzupełnia `learn-project` na podstawie sekcji „Wnioski z review” w `docs/REVIEW.md` projektów.
Tylko wzorce niezależne od gry. Format: wzorzec — poprawnie — źródło / liczba gier.

## Kalki i frazeologia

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
- Rodzaj gramatyczny mówiącego niezgodny z postacią — sprawdzaj kontekst sceny — wyjściowa lista
- Angielskie cudzysłowy "…" w PL — „…” — wyjściowa lista
- „niesamowicie” jako fałszywy przyjaciel dla *eerie* w kontekście grozy/zbrodni — „upiornie”, „nieswojo”, „przerażająco” — Murders on the Yangtze River
- Liczba mnoga rzeczowników niepoliczalnych (np. *ashes* → „popioły” zamiast „popiół”, gdy chodzi o popiół z papieru) — Murders on the Yangtze River
- Pozostawione bez przekładu pojedyncze zdania/opcje `PL == EN` w dużym korpusie — zawsze uruchamiaj `review_tools.py completeness` przed wydaniem — Murders on the Yangtze River
- Kalki konstrukcji ilościowych („bez dość X” dla *without enough X*, „z N więcej X” dla *with N more X*) — „nie zabrałeś dość X”, „z +N X” / „z N dodatkowymi X” — UFO 50
- Pomylenie/przesunięcie kwestii między sąsiednimi kluczami w długiej serii podobnych linii cutscenki — sprawdzaj dokładnie treść EN każdego klucza przy wklejaniu — UFO 50
