# Glosariusz — TROUBLESHOOTER: Abandoned Children
*Wersja: 0.1.0-rc5 · Data: 2026-11-17*

## 1. Świat gry, firma i tryby rozgrywki

| EN | PL | Uwagi |
|---|---|---|
| Troubleshooter | troubleshooter / troubleshooterka | Nazwa licencjonowanej profesji; w tytule gry bez tłumaczenia. W zdaniach odmieniać (*troubleshootera, troubleshooterzy*). |
| Troubleshooter: Abandoned Children | Troubleshooter: Abandoned Children | Oficjalny tytuł gry pozostaje w oryginale (`Keyword:#26668`, `#31249`). Nazwa tajnego projektu w fabule (`Project 『 Abandoned Children 』`) to *Projekt 『 Porzucone dzieci 』*. |
| Extra Story - White Lion and Black Witch / Crimson Crow | historia dodatkowa: Biały Lew i Czarna Wiedźma / Karmazynowy Kruk | Podtytuły oficjalnych dodatków DLC, bez osieroconych końcowych myślników. |
| Company | firma | Firma gracza, nie kompania wojskowa; zmienna `$CompanyName$` nietknięta. |
| New Company | Załóż firmę | Polecenie menu startowego (`Keyword:#4816`) oraz odwołanie w SecondWind/ParallelWorld (`Keyword:#29257`). |
| Contractor | najemnik / najemniczka | Profesja półświatka (`MasteryType/Contractor`); wyjątek budowlany `construction contractors` to *firmy budowlane*. |
| Vill | vill | Waluta świata gry; po liczebniku nieodmienna (*100 vill*), ogólnie dopuszczalna odmiana (*ville*). |
| Troublebook | Dziennik spraw | System wpisów, misji i encyklopedii świata gry. |
| Case Record | rejestr spraw | Archiwum zakończonych spraw i wydarzeń fabularnych. |
| Joint Training | wspólne ćwiczenia | Tryb symulacji i walk treningowych (`[!JointTrainingBotTeam]`). |

## 2. System rozwoju i interfejs (UI)

| EN | PL | Uwagi |
|---|---|---|
| Mastery / Masteries | talent / talenty | System rozwoju postaci; nigdy nie mieszać ze zdolnościami (*Ability*). |
| Mastery Board | tablica talentów | Konsekwentnie w UI i samouczkach. |
| Mastery Set | zestaw talentów | Premie za kombinacje talentów. |
| Unique Mastery | unikatowy talent | Specjalny talent osobisty postaci. |
| Ability | zdolność | Aktywna lub bierna zdolność na pasku akcji; odróżniać od talentu (*Mastery*). |
| Training Points | punkty treningowe | Koszt wyposażania talentów na tablicy. |
| Workmanship | wprawa / rzemiosło | Parametr biegłości rzemieślniczej (*wprawa*) oraz ogólna kategoria wytwarzania. |
| Continue | Kontynuuj | Menu główne i ekrany wznawiania. |
| Exit Game | Wyjdź z gry | Przycisk zamknięcia gry. |
| Options | Ustawienia / Opcje | *Ustawienia* dla konfiguracji gry; *Opcje* dla wyborów kontekstowych. |
| Save | Zapisz / Uratuj | *Zapisz* w menu i systemie zapisu; *Uratuj* w celach misji ratunkowych. |

## 3. Walka, zasoby, parametry i stany

| EN | PL | Uwagi |
|---|---|---|
| HP | PŻ | Punkty życia; w technicznych tagach/kluczach pozostaje `HP`. |
| Vigor | wigor | Zasób bojowy postaci; różne terminy KO bywają jednym EN — sprawdzać kontekst. |
| Rage | furia / Gniew | Zasób bestii to *furia*, stan bojowy `Buff_Anger` to *Gniew*. |
| Action Point(s) | punkt(y) akcji | Skrót *PA* wyłącznie w ciasnym UI. |
| Action Time | czas do następnej tury | Parametr kolejki tur; nigdy nie tłumaczyć jako *czas akcji*. |
| ESP Power | moc ESP | Skrót *ESP* bez zmian w całym świecie gry. |
| Attack Power | siła ataku | Statystyka ataku. |
| Hit Chance | szansa trafienia | Statystyka celności. |
| Critical Hit / Critical Hit Chance | trafienie krytyczne / szansa trafienia krytycznego | Mechanika i statystyka krytyków. |
| Block | szansa bloku / zablokuj | Statystyka obronna vs akcja blokowania użytkownika na czacie. |
| Overcharge | przeciążenie | Stan i mechanika ładunków elektrycznych. |
| Cover | osłona / osłanianie | Osłona terenowa vs zdolność/talent osłaniania sojusznika. |
| Out of Action | wyłączony z walki / wyeliminuj z walki | `All allies out of action` → *Wszyscy sojusznicy wyłączeni z walki*; `Put all enemies Out of Action` → *Wyeliminuj z walki wszystkich wrogów*. |
| Overkill | nadmierne obrażenia | Mechanika dodatkowych korzyści po przekroczeniu pozostałych PŻ celu; zachować `$OverKill$`. |
| Death Blow / Perfectkill | śmiertelny cios / perfekcyjne zabójstwo | Mechaniki premiowe eliminacji wroga. |
| Stand By / Watch / Patrol | Oczekiwanie / Obserwacja / Patrol | Nazwy stanów jednostek i etykiety Help. Rozkaz kontrolera dronów to *Czekaj*. |
| Overwatch | czuwanie / ostrzał na czuwaniu | Reakcyjny stan bojowy strzelców. |
| Chain Fire | Seria strzałów | Wspólna nazwa talentu, zdolności i efektu `SerialShot`. |

## 4. Klasy postaci i przedmioty

| EN | PL | Uwagi |
|---|---|---|
| Fighter | Wojownik | Klasa `Job/Fighter` (KO `싸움꾼`, walka wręcz/pałki), typ talentów, Help i prefiksy `%s wojownika`. |
| Warrior | Zbrojny | Klasa `Job/Warrior` (KO `전사`, broń dwuręczna), typ talentów, Help i prefiksy `%s zbrojnego`. |
| Elementalist | Władca żywiołów | Klasa `Job/Mage`, Help, płaszcz i prefiksy `%s władcy żywiołów` współdzielone przez 6 specjalizacji. |
| Marauder / Sweeper / Scavenger | Grabieżca / Czyściciel / Zbieracz | Klasy `Job/Marauder` (*Grabieżca*) i `Sweeper` (*Czyściciel*), talent `Mastery/Scavenger` (*Zbieracz*). |
| Equipment / Inventory | wyposażenie / ekwipunek (magazyn) | *Wyposażenie* dla założonego sprzętu, *magazyn* dla firmy, *ekwipunek* dla listy podręcznej. |
| Machine Pistol / Sniper Rifle / Sneakers | pistolet maszynowy / karabin snajperski / trampki | Ujednolicone kategorie przedmiotów (`fix199`); nazwy własne modeli bez zmian (`Drake`, `Caper`). |
| Psi-Stone | kamień psioniczny | Surowiec energetyczny i element rzemiosła. |

## 5. Państwa, instytucje, toponimy i infrastruktura

| EN | PL | Uwagi |
|---|---|---|
| Valhalla / Odin / Yggdrasil | Valhalla / Odin / Yggdrasil | Nazwy własne bez spolszczania do *Walhalla*/*Odyn* (`Odin` nieodmienne). |
| Caras Union / East(ern) Alliance | Unia Caras / Sojusz Wschodni | Mocarstwa sąsiadujące z Valhallą (`fix194`); techniczne filtry nazw zachowują EN. |
| National Police of Valhalla (VHPD) | Policja Krajowa Valhalli (VHPD) | Główna instytucja policyjna (`fix194`); skrót *VHPD* bez zmian. |
| Standing Committee / Court Supervisor | Stały członek (członkini) rady / Nadzorca (Nadzorczyni) obrad | Tytuły Rady Najwyższej Valhalli (`fix202`) z rozróżnieniem płci. |
| Deputy officer | zastępca komendanta | Funkcja Javiera w komisariacie Wind Wall (`fix202`). |
| Wind Wall District | dzielnica Wind Wall | Odmieniać polski rzeczownik pospolity (*w dzielnicy Wind Wall*). |
| Gold Hand / Silver Cloud | Gold Hand / Silver Cloud | Nazwy własne rejonów, stacji, alei i parku pozostają po angielsku (`fix203`, `fix205`). |
| Red Mining District / Iron Forest | Czerwona Dzielnica Górnicza / Żelazny Las | Spolszczone nazwy głównych obszarów (`fix206`, `fix216`). |
| Ashen Sea / Ashen River / Ashen Harbor | Morze Ashen / rzeka Ashen / Popielny Port | Morze i rzeka zachowują człon *Ashen*, port i ulica to *Popielny Port* / *Ulica Popielnego Portu*. |
| Crow's Ruin(s) | Ruiny Crow | Toponim z nieodmiennym *Crow*; tytuł DLC `Crimson Crow` to *Karmazynowy Kruk*. |
| Shooter Street / Moonlight Street | ulica Shooter / ulica Moonlight | Człony *Shooter* i *Moonlight* bez tłumaczenia (`fix216`). |
| Shouting Horn | Shouting Horn | Nazwa baru w oryginale EN (`fix190`). |
| electronic / electric web(s) | ogrodzenie / ogrodzenia elektryczne | Infrastruktura obronna przeciw bestiom (`fix192`). |
| Reaved Trailer | Skradziona przyczepa | Tytuł misji (`fix204`); w opisach pojazdów rozróżniać przyczepę, naczepę i ciężarówkę. |

## 6. Frakcje, organizacje, projekty, bestie i maszyny

| EN | PL | Uwagi |
|---|---|---|
| Spoonism / Spoonists / Spoonage | Spoonism (łyżkizm) / Spoonists (Spooniści) / Łyżkowanie | W lm wyłącznie *Spooniści*; `Spoonist Rioter` → *Zadymiarz Spoonismu* (`fix215`). |
| Vendetta / White Tiger / Black Tiger / Angry Bull / Skull / Drifter Clowns / Hanged Crown / Red Sand Companion / Dusk Companion / Black Pearl / Vermilion / Arwall / Silverlining | bez zmian (EN) | Nazwy gangów, korporacji, jednostek wojskowych i firm pozostają w oryginale EN. |
| Undying / Undying Ember | Nieumierający / Niegasnący żar | *Nieumierający* (odmienne) dla obiektów eksperymentów; *Niegasnący żar* jako osobny tytuł. |
| Assassin Child | Dziecko-zabójca | Nazwa projektu i jednostek z łącznikiem oraz odmianą obu członów (`fix191`). |
| Red Panda Style / red panda | Styl Czerwonej Pandy / panda czerwona | Wielkie litery w nazwie stylu; małe dla zwierzęcia. Zachować *Violent* vs *Ferocious*. |
| Crabmit | krabmit | Spolszczona pisownia z odmianą (`fix211`). |
| Tima / Yasha | tima / yasha | Odmieniane po polsku; przywódca tim to *Srebrny* (`Silver`, `fix198`). |
| Negoori / Mungo / Draki / Dorori | negoori / mungo / draki / dorori | Nazwy gatunków **nieodmienne** w polszczyźnie (`fix215`); w `#28367` *dorastające* vs *dojrzałe negoori*. |
| Bicron / Destron | Bicron (bicron) / Destron (destron) | Pisownia przez `c` (*bicron*, `fix215`) z polską odmianą; modele specjalne *Schwarz Bicron/Destron*. |

## 7. Zasady gramatyczne i techniczne

- **Wołacze:** po tytułach adresatywnych (*panie, pani, panno, doktorze, profesorze, inspektorze, szefie*) obowiązuje wołacz (*Albusie, Sionie, Heixingu, Letonie, Scotcie, Turku, Na-amie, Aliso, Bianko, Villeroso*); nieodmienne (*Irene, Kylie, Ray, Giselle, Anne, Misty, Marco, Roberto*). Samodzielne imiona w dialogach potocznych pozostają w mianowniku.
- **Rodzaj gramatyczny:** nie zgadywać po EN; rozstrzygać wg `[!speaker:...]`, kolumny `KO`, `Sentence/*.xml` oraz `AgeType`/`DialogTypingSound` w `Objectinfo.xml`.
- **Myśli wewnętrzne:** ujmować w polskie cudzysłowy `„…”` (`fix218`). W oficjalnych powitaniach (`Greetings`/`Hello`) stosować *Dzień dobry* zamiast *Witam*.
- **Ograniczenia:** nie tłumaczyć ścieżek, API, ID, tagów `[!…]`; zachować kolejność tokenów CEGUI, zmiennych `$...$` i `printf`.
