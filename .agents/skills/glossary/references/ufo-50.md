# Glosariusz główny — UFO 50 (System LX i konwencje wspólne)

Każda gra z kolekcji (`01`–`50`) oraz system biblioteki (`00`) ma własny glosariusz w `translation/games/<NN>/glossary.md` oraz własny folder roboczy `translation/games/<NN>/`. Poniższe zasady i terminy systemowe obowiązują spójnie w całej kolekcji.

## Postacie (System / Biblioteka LX)
*(W systemie `00` brak mówiących postaci fabularnych; postacie mówiące występują w poszczególnych grach `01`–`50` i są zapisywane w ich lokalnych plikach `translation/games/<NN>/glossary.md`.)*

| Postać | Rodzaj | Do gracza / do innych | Ton | Odmiana |
|---|---|---|---|---|
| — | — | — | — | — |

## Zasady ogólne
1. **Wielkie litery (CAPS)**: w oryginale niemal wszystkie teksty UI i wiele gier pisane są wielkimi literami (`UPPERCASE`) z uwagi na czytelność fontów pikselowych 8×8. Zachowuj wielkość liter jak w `en.json` dla danego klucza (jeśli EN jest CAPS → PL CAPS z polskimi znakami `ĄĆĘŁŃÓŚŹŻ`; jeśli EN ma mieszaną wielkość liter → PL normalnie).
2. **Limity `*_lim`, `*_wl`, `*_wc` (`limits.json`)**:
   - `lim` = maksymalna liczba znaków w jednej linii / polu.
   - `wl` = maksymalna liczba linii; `wc` = maksymalna szerokość linii w znakach.
   - Tłumaczenie musi mieścić się w limitach z `limits.json` (z ewentualnym marginesem tylko tam, gdzie UI wyraźnie ma zapas, ale domyślnie ściśle przestrzegamy `lim` / `wl`×`wc`).
3. **Tokeny i placeholdery**: zachowuj bez zmian `*`, `**`, `@`, `#`, `[1]`, `[2]`, `{0}`, `{1}`, `{D}`, `{L}`, `{R}`, `{U}`.
4. **Nazwy własne gier i firm fikcyjnych**:
   - `UFO SOFT`, `LX SYSTEMS`, `LX`, `UFO 50` — bez tłumaczenia.
   - Tytuły 50 gier (np. `BARBUTA`, `MORTOL`, `VELGRESS`, `GRIMSTONE`, `NIGHT MANOR`, `MINI & MAX`) — zostają w oryginale (chyba że glosariusz danej gry stanowi inaczej).

## Słownik wspólny (System LX i cele gier)

| EN | PL | Uwagi |
|---|---|---|
| LIBRARY | BIBLIOTEKA | Ekran wyboru 50 gier |
| TERMINAL | TERMINAL | Konsola kodów LX |
| MILESTONES | OSIĄGNIĘCIA | Nagrody w bibliotece |
| GARDEN | OGRÓD | Tryb/ekran prezentów w bibliotece |
| GIFT | PREZENT | Nagroda do Ogrodu z gry |
| GOLD | ZŁOTO / ZŁOTA DYSKIETKA | Cel główny ukończenia gry |
| CHERRY | WIŚNIA / WIŚNIOWA DYSKIETKA | Cel mistrzowski gry |
| DISK / DISKS | DYSKIETKA / DYSKIETKI | Nośnik gier LX |
| PROFILE | PROFIL | Profil gracza |
| SETTINGS | USTAWIENIA | Menu opcji |
| GAME CONTROLS | STEROWANIE | Ekran sterowania gry |
| FAVORITES | ULUBIONE | Filtr biblioteki |
| CHRONOLOGY | CHRONOLOGIA | Sortowanie po roku |
| ALPHABETICAL | ALFABETYCZNIE | Sortowanie |
| MULTIPLAYER | WIELOOSOBOWA | Filtr |
| COOPERATIVE | KOOPERACJA | Tag trybu |
| VERSUS | RYWALIZACJA | Tag trybu |
| STAGE | ETAP | Wspólne w grach zręcznościowych |
| LEVEL | POZIOM | Wspólne |
| ROUND | RUNDA | Wspólne |
| WAVE | FALA | Wspólne |
| SCORE | WYNIK | Wspólne |
| HIGH SCORE / HISCORE | REKORD | Wspólne |
| LIVES | ŻYCIA | Wspólne |
| CONTINUE | KONTYNUACJA / KONTYNUUJ | Zależnie od kontekstu (menu vs licznik) |
| GAME OVER | KONIEC GRY | Wspólne |
| PRESS [2] / ** TO START | NACIŚNIJ [2] / **, ABY ROZPOCZĄĆ | Zależnie od limitu `lim` |
| BACK TO LIBRARY | POWRÓT DO BIBLIOTEKI / Wróć do biblioteki | Menu pauzy (`Wróć do biblioteki` mieści się w `lim: 18`) |
| RESUME / RESUME GAME | WZNÓW / WZNÓW GRĘ | Menu pauzy |
| RESET GAME | ZRESETUJ GRĘ | Menu pauzy |
| QUIT | WYJDŹ | Menu |
| CRT EFFECT | EFEKT CRT | Opcje obrazu |
| PIXELPERFECT | PIKSEL 1:1 | Opcja skalowania (`lim: 12`) |
