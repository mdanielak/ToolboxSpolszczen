<!-- Glosariusz gry Mina the Hollower: kopia z projektu (glossary.md), spolszczenie 0.9-rc1, 2026-11-22. Źródło prawdy pozostaje w projekcie gry. -->

# Glosariusz — Mina the Hollower (EN → PL), spolszczenie 0.9-rc1

Stan: **ustalony** (2026-11-21), podstawa nowego przekładu w `translation/pl/`. Źródło: tekst gry (build 24161969).
v4/v5 to cudze wersje (kolega, Gemini 3.8 Flash) — leżą w `translation/v4|v5/` wyłącznie jako materiał
porównawczy; ich formy podano niżej tylko jako ostrzeżenie. Glosariusz Shovel Knight to inny świat: przejęto
z niego wyłącznie konwencje UI. Nowe nazwy ustalane w trakcie przekładu trafiają do sekcji 12.

## 1. Zasady ogólne

1. **Jedna nazwa = jedna forma** wszędzie: dialogi, menu, e-manual, bilety, plansze bossów, tabliczki, gazeta.
2. **Imiona postaci zostają** i odmieniają się po polsku: Minę, Lionela, Thorne'a, Evrę, Rhene (nieodm.),
   Legovicha, Pawnty'ego, Pinky'ego, Klumpy'ego. Wyjątek: imiona-kalambury (Rodney/Iris → Pręcik/Tęczówka,
   Meowstro → Miauestro, Loonard → Lunnard, Dr. Naught → Doktor Zero).
3. **Nazwy opisowe tłumaczymy** (miejsca, przedmioty, ulepszenia, epitety bossów). Nazwy-wymysły bez znaczenia
   (Ossex, Queensbury, Coltrane, Nox, Tenebrous, Thalassion) zostają.
4. **Etykiety mówców będące rzeczownikami pospolitymi** tłumaczymy — zawsze tą samą formą (sekcja 4).
5. **Mina jest kobietą**: zrobiłaś, gotowa, Drążaczka. Gracz = Mina.
6. **Wielkie litery**: nazwy przedmiotów/mechanik w tagu koloru — wielką literą każdego członu rzeczownikowego
   jak w EN („Fiolka Plazmy”, „Generator Iskry”); ten sam termin w zwykłym zdaniu bez tagu — małą („kup fiolki”).
   Ulepszenia broni: „Ulepszenie – Buława grozy” (wielka tylko pierwsza litera nazwy).
   Tytuły gazety, nagłówki e-manuala i opcje menu — wielka tylko pierwsza litera, chyba że to nazwa własna.
7. **Typografia**: cudzysłów „…”, wielokropek „…” (jeden znak), półpauza „ – ” w zdaniu, łącznik bez spacji
   w wyrazach. Font gry ma wszystkie te znaki. **Nigdy `\r`**. Łamanie wiersza `\n` tylko tam, gdzie EN
   (można przesunąć w obrębie tekstu). Urwane słowo: „spokoj-” (łącznik, jak EN).
8. **UI krótko**: etykiety menu i nazwy przedmiotów do ok. 130% długości EN; bez kropki na końcu etykiet.
   Opisy: pełne zdania, 3. os. lub 2. os. („Zwiększa obrażenia…”, „Naciśnij…”). Teksty WIELKIMI LITERAMI
   w EN zostają wielkimi.

## 2. Znaczniki i makra (technika)

| Element | Zasada |
|---|---|
| `<f cn=X>…</f>` | kolor nazwy; zachować kolor przy tym samym pojęciu; wewnątrz wolno odmieniać („z <f cn=bn>Kośćmi</f>”). Tagi zostają w tej samej liczbie i z tymi samymi atrybutami (kolejność fragmentów wolno zmienić). |
| `<s>`, `<w>`, `<au …>`, `<rnd>` | efekty (drżenie, fala, dźwięk); obejmują odpowiadający fragment PL |
| `<b action=…>`, `<b anim=…>` | ikony przycisków/HUD; bez zmian, mogą zmienić pozycję w zdaniu |
| `[!Player]` | **zawsze zostaje makrem** (gracz może nadać profilowi imię — „REGISTER YOUR NAME”). Zdanie ustawiaj tak, by makro stało w mianowniku: „[!Player], posłuchaj”, „Nazywam się [!Player]”. Wołacz-mianownik dopuszczalny w mowie potocznej („Cześć, [!Player]!”); zamiast „panno [!Player]”, „moja droga [!Player]” — przestawienie („[!Player], moja droga, …”). |
| `[!Lionel]`, `[!Thorne]`, `[!Evra]`, `[!KeyMiser]`, `[!Vaamir]`, `[!StrandedFish]` | rozwijają się do `<f cn=kolor>Imię</f>` w mianowniku. **Nigdy nie doklejaj końcówki** (`[!Thorne]a` = „Thornea”). W przypadku zależnym wpisz odmienioną nazwę w tagu makra: `<f cn=lion>Lionela</f>`, `<f cn=thorne>Thorne'a</f>`, `<f cn=evra>Evrę</f>`. Kolory: Lionel=`lion`, Thorne=`thorne`, Evra=`evra`, KeyMiser=`keym` (Freeton), Vaamir=`vaamir`, StrandedFish=`bert` (Bertram). Walidator to akceptuje. |
| `[@pay]`, `[@gs]`, `[@keys]`… | liczby/wartości; konstrukcja odporna na liczbę („za [@pay] Kości”, „Kości: [@pay]”) |
| `%i %s %d %02d %llu %.2f` | bez zmian, ta sama kolejność |

Walidacja: `tools/new_tl.py put|validate` (rozwija makra mówców; pilnuje tagów, makr, printf, `\r`, `\n`).

## 3. Ton i zwracanie się

| Postać / grupa | Forma wobec Miny | Rejestr |
|---|---|---|
| Lionel (baron) | ty, ciepło-dostojnie („moja droga”) | dworski, lekko staroświecki, patos mecenasa postępu |
| Pan Furgus (kot-kamerdyner) | panienka (3. os.: „panienka zechce”) | wyszukana uprzejmość lokaja |
| Thorne (marszałek) | ty, szorstko, z pogardą | wojskowy, krótkie zdania |
| Cappy, żołnierze, robotnicy | panienko / ty | prosto, serdecznie |
| Marynarze, żebracy, górnicy, rybacy | ty, gwara | środki polskie: „ino”, „tera”, „se”, „ze”, „nie ma co”, ucinane końcówki; **pisownia z ogonkami** (nie „sie”). Nie kalkować apostrofów. |
| Legovich (szkocki kowal) | ty | silna, ale czytelna stylizacja gwarowa („Jak leci, [!Player]? Mom tu piykno broń”) |
| Jackdaw (cockney) | ty | cwaniacka gwara miejska („kumasz?”, „panie dzieju”) |
| Żaby z bagien (zespół, Pinky, Lucky) | ty, „bébé”, „cher” | cajuńskie wtręty francuskie zostają po francusku |
| Buffo (prosta żaba) | ty | łamana polszczyzna bezokolicznikowa („Ty pomóc żaba”) |
| The Duke | wybawczyni | stylizacja szekspirowska, inwersja, „lecz”, „mej” |
| Klumpy (klaun-kalamburzysta) | ty | rymy i kalambury kostne — oddawać efekt, nie słowa |
| Dzieci | ty | żywo, krótko |
| Duchy, Evra, Elizabeth | ty | podniośle, archaicznie |
| Kupcy | ty / panienko | zachwalanie („Witam, witam!”, „Towar pierwsza klasa!”) |

Powitania: „Greetings/Hello” → „Dzień dobry” (obcy), „Witam” (kupiec), „Cześć” (dziecko, kumpel),
„Witaj” (podniośle: Lionel, duchy). „Good evening” → „Dobry wieczór”.

## 4. Etykiety mówców (arkusz speakers — jedna forma)

| EN | PL | Uwagi |
|---|---|---|
| Mina / Lionel / Thorne / Cappy / Cicero / El | bez zmian | |
| Robed Figure | Postać w płaszczu | nie „w todze” |
| Trooper | Żołnierz | też DeadTrooper, GuardThorne |
| Fellow | Jegomość | |
| Lady | Dama | |
| Gent | Dżentelmen | |
| Laborer / Worker / Weaver | Robotnik / Pracownik / Tkaczka | |
| Townspossum | Oposica | |
| Sailor / Boatswain / Seafarer / Sea Otter | Marynarz / Bosman / Wilk morski / Wydra morska | |
| Shadow / Voice / Ghost / Cat Ghost | Cień / Głos / Duch / Kot-duch | |
| Mr. Furgus | Pan Furgus | |
| Kid | Koźlę (CampfireKidGoat, też Ghost), Dzieciak (KidOrphan) | |
| Chickadee / Squealer / Galloway | Sikorka / Prosiaczek / Galloway | dzieci przy ognisku |
| Urchin / Orphan / Rascal / Newsie | Ulicznik / Sierota / Urwis / Gazeciarz | |
| Aproner | Gospodyni | |
| Jackdaw | Kawka | |
| Madam | Madame | psia dama, afektacja |
| Socialite | Bywalczyni | |
| Jub the Pariah | Jub Parias | |
| Villager | Mieszkaniec | |
| Pauper | Nędzarz | |
| Rich Lady / Dandy | Bogaczka / Dandys | |
| Beggar / Vagrant / Tramp | Żebrak / Włóczęga / Obdartus | trzy różne |
| Frayd / Freeton / Komodore | Frayd / Freeton / Komodor | |
| Meowstro | Miauestro | |
| Glazier Joe | Szklarz Joe | |
| Provisioner | Zaopatrzeniowiec | |
| Lady Susan | Lady Susan | w zdaniu „lady Susan” |
| Host | Gospodarz | karczmarz |
| Passenger | Pasażer | |
| Ticketer / Engineer / Coachman | Konduktor / Maszynista / Stangret | |
| Lad | Chłopak | |
| Loonard | Lunnard | |
| Wrecker | Złomiarz | |
| Scientist / Scholar / Teacher / Apprentice | Naukowiec / Uczony / Nauczycielka / Praktykant | |
| Dr. Naught | Doktor Zero | |
| Kindly Hag | Dobra Wiedźma | |
| Captain Greaves | Kapitan Greaves | |
| Fiancé / Fiancée / Bachelor | Narzeczony / Narzeczona / Kawaler | |
| Creakin' Roy | Skrzypiący Roy | |
| Ring Master | Mistrz Pierścieni | Ring Dive Parlor |
| Mrs. Sodsby | Pani Sodsby | grabarka |
| The Duke | Książę | |
| Piece | Kawałek | |
| Rupert's Cousin | Kuzyn Ruperta | |
| Scarecrow | Strach na wróble | |
| Corvidden | Corvidden | lm. Corviddenowie |
| Rodney / Iris | Pręcik / Tęczówka | |
| Tomato Farmer / Cured Farmer | Plantator pomidorów / Uleczony rolnik | |
| Leaf / Mourner | Liść / Żałobnik | |
| Foreman | Sztygar | |
| Cyclist | Rowerzysta | |
| pozostałe imiona (Muriel, Pokop, Vitas, Armand, Legovich, Klumpy, Elizabeth, Evra, Kearnes, Pawnty, Panino, Brandish, Holden, Knitts, Drillhardt, Fizz, Scotty, Willis, Ack, Dak, Juno, Maxi, Poppit, Grinnsly, Blaise, Franz, Tubert, Rhene, Cliff, Stan, Zach, Gumbo, Irwin, Durwin, Buffo, Pinky, Lucky, Brac, Bertram, Belvedere, Ophidio, Midden, Rupert, Mirren, Abbott, Gourdan, Luxy, Deluxy, Vaamir, Lindy, Lena, Furl, Roma, Thornicroft, Papa Madd, ????) | bez zmian | |

## 5. Świat i miejsca (mapa, obszary, bilety)

| EN | PL | Uwagi |
|---|---|---|
| Tenebrous Isle / the Isle / Isles | Wyspa Tenebrous / Wyspa / Wyspy | „na Wyspie Tenebrous”; samo `<f cn=tenb>Tenebrous</f>` = „Tenebrous” |
| Tenebrous Sea | Morze Tenebrous | |
| Tenebrous Times (gazeta) | Kurier Tenebrous | |
| Ossex | Ossex | nieodm.: „w Ossex” |
| Radiant Manor (Foyer) | Promienny Dwór (Hol Promiennego Dworu) | |
| Central Station | Dworzec Centralny | |
| Hollower's Guild / Guild Hall | Gildia Drążaczy / Siedziba Gildii | |
| Kear Institute | Instytut Kearów | |
| Underlab(s) | Podlab(y) | m.: Podlabu, w Podlabie |
| Pawnty's Exchange | Lombard Pawnty'ego | |
| Legovich's Arms | Zbrojownia Legovicha | |
| Trinket Bazaar / Emporium / Atelier | Bazar Błyskotek / Dom Towarowy / Atelier | |
| Music Hall | Teatrzyk Rewiowy | |
| High Street / City Center / Courtyard / Bowery / Gutterways | Główna Ulica / Centrum / Dziedziniec / Zaułki / Rynsztoki | |
| Strategy Center / Attic / Residence | Sztab / Strych / Dom mieszkalny | |
| Loner's Landing | Przystań Samotnika | |
| Blighted Docks / Boardwalk / Belowdecks / Shipwreck | Zniszczone Doki / Promenada / Pod pokładem / Wrak | |
| Southern Outskirts / Commons / Grassland | Południowe Rubieże / Błonia / Łąki | |
| Eastern Heath / Western Wilds | Wschodnie Wrzosowisko / Zachodnie Ostępy | |
| Occupied Bridge / Rebel Barracks / Molten Foundry | Zajęty Most / Koszary Buntowników / Roztopiona Odlewnia | |
| Mourner's Mile | Aleja Żałobników | |
| Queensbury Crypt | Krypta Queensbury | |
| Knight's Rest / Old Graveyard / Mina's Grave | Spoczynek Rycerza / Stary Cmentarz / Grób Miny | |
| Backwaters | Rozlewiska | |
| Nox's Bayou / Bayou | Bagno Noxa / bagno | |
| Shanty Swamp | Bagienna Osada | |
| Boat Bog / Big Lagoon / Moonlit Path / Thick Thicket | Łodziowe Bagno / Wielka Laguna / Księżycowa Ścieżka / Gęsty Gąszcz | |
| Bayou Brew | Bagienny Napar | |
| Kindlewood | Rozpałkowy Las | |
| Septemburg | Wrzesienburg | także bilet |
| Crow Town | Krucze Miasto | |
| Bone Beach / Sandfalls / Sifted Sands | Kościana Plaża / Piaskospady / Przesiane Piaski | |
| Dreadworm | Czerw Grozy | |
| Coltrane Peak | Szczyt Coltrane | |
| Frigid Station | Mroźna Stacja | |
| Agnes Express | Ekspres Agnes | |
| Astral Orrery / Orrery | Astralne Planetarium / Planetarium | |
| Stellarium / Brainarium | Stellarium / Mózgarium | |
| Solemn / Swampy / Windy / Shoreline / Frozen / Starry / Prime Generator | Generator Żałobny / Bagienny / Wietrzny / Nadbrzeżny / Mroźny / Gwiezdny / Główny | |

## 6. Mechaniki, waluty, UI

| EN | PL | Uwagi |
|---|---|---|
| Hollower(s) | Drążacz(e); Mina = Drążaczka | „Mina the Hollower” = „Mina Drążaczka” |
| Hollowing / burrow | drążenie / zagrzebać się | |
| Wallower(s) | Taplacz(e) | kalambur do Hollower |
| Bones (waluta) | Kości | |
| Bone Up / Boning Up / BONE UP! | Wzmocnienie / wzmacnianie / WZMOCNIENIE! | |
| Bonestone (Dust/Flakes/Shard/Crystal/Chunk) | Kościokamień (Pył / Płatki / Odłamek / Kryształ / Bryła kościokamienia) | |
| Bone Sinterer | Spiekacz Kości | |
| Kear(s) | Kear(y); D. lm. Kearów | klucze |
| Health / Health Bar | zdrowie / pasek zdrowia | |
| Health Rose / Plasma Rose | Róża Zdrowia / Róża Plazmy | |
| Plasma / Plasma Vial / Vial Pouch | Plazma / Fiolka Plazmy / Sakwa na Fiolki | |
| Spark / Sparks | Iskra / Iskry | |
| Spark Generator / Spark Tower | Generator Iskry / Wieża Iskry | |
| Spark Orb / Spark Container | Kula Iskry / Pojemnik na Iskry | |
| Sidearm(s) | broń dodatkowa / bronie dodatkowe | „Sidearms Level %i” → „Broń dodatkowa – poziom %i” |
| Weapon(s) | broń / bronie | |
| Attack / Defense Level %i | Atak – poziom %i / Obrona – poziom %i | |
| Joule(s) | dżul(e) | |
| Small/Medium/Large Joule Jar | Mały/Średni/Duży słoik dżuli | |
| Joule Box / Joule Alembic / Joule Lens / Joule Syringe | Skrzynka Dżuli / Alembik Dżuli / Soczewka Dżuli / Strzykawka Dżuli | |
| Trinket(s) / Trinket Bag / Trinket Chest | Błyskotka / Sakiewka na Błyskotki / Skrzynia z Błyskotkami | |
| Beastium / Beastium Convergence / Beast Mina | Bestium / Zbieżność Bestium / Bestia Mina | |
| Cloak Upgrade | Ulepszenie płaszcza | |
| Dual Sidearm Permit | Zezwolenie na Dwie Bronie | |
| Sidearm Recoverer / Duplicator | Odzyskiwacz Broni / Powielacz Broni | |
| Train Pass | Bilet kolejowy | |
| Isle Map / Enhanced Map / All-Seeing Skull | Mapa Wyspy / Ulepszona Mapa / Wszechwidząca Czaszka | |
| Memory Goggles | Gogle Pamięci | |
| Training Dummy | Manekin treningowy | |
| Modifiers / Feats | Modyfikatory / Wyczyny | |
| New Game Plus (+%i) / Game+%i | Nowa gra+ (+%i) / Gra+%i | |
| Profile | profil | |
| Warp home | Powrót do domu | |
| Press / Hold / Release | Naciśnij / Przytrzymaj / Puść | |
| Tips | Porady | |
| Exit / Options / Default | Wyjście / Opcje / Domyślne | |

## 7. Broń (główna) i ulepszenia

| EN | PL | Ulepszenia |
|---|---|---|
| Nightstar (bicz) | Nocna Gwiazda | Dread Mace → Buława grozy; Afterstrike → Dobicie |
| Blaststrike Maul | Młot Wybuchowy | Boom Charge → Wybuchowe natarcie; Spin Rush → Wirujący szał |
| Whisper and Vesper (sztylety) | Szept i Nieszpór | Lunging Cut → Cięcie z wypadu; Throwing Dagger → Rzut sztyletem |
| Guardian Casket (tarcza-trumna) | Trumna Strażnicza | Coffin Toss → Rzut trumną; Grave Counter → Grobowa riposta |
| Battery Buster (kij) | Bateryjny Tłuczek | Burst Shot → Strzał wyładowania; Charge Swing → Naładowany zamach |

Format: „Ulepszenie – Buława grozy”.

## 8. Bronie dodatkowe i narzędzia

| EN | PL |
|---|---|
| Volt Hatchet | Toporek Woltowy |
| Gyro Dagger | Żyrosztylet |
| Recall Disc | Dysk Powrotu |
| Dynamo Lantern | Latarnia Dynamo |
| Drill Driver | Świdrotaran |
| Bounding Bombs | Skaczące Bomby |
| Iron Steed | Żelazny Rumak |
| Hollower's Rocks | Kamienie Drążacza |
| Fog Thrower | Miotacz Mgły |
| Mist Jar | Słój Mgły |
| Beckoning Collar | Obroża Przywołania |
| Gnawing Ghosts | Gryzące Duchy |
| Deflector Parasol | Parasolka Odbijająca |
| Fishing Rod / Angler's Raft / Gilded Rod | Wędka / Tratwa Wędkarza / Złocona Wędka |
| Phonograph | Fonograf |

## 9. Bossowie (plansze „- Nazwa -”)

| EN | PL |
|---|---|
| Nether Kraken | Kraken z Otchłani |
| Nox's Beast | Bestia Noxa |
| The Duchess | Księżna |
| The Carving Man | Snycerz |
| Mined Mind | Wydrążony Umysł |
| Major Miner | Górnik Major |
| Madd House | Dom Maddów |
| Locomotress Agnes | Lokomotywa Agnes |
| Lumenarks | Lumenarkowie |
| The Congealed | Zakrzepli |
| Frozen Horror | Lodowa Zgroza |
| Mock Moon | Fałszywy Księżyc |
| Furgus The Faithful | Wierny Furgus |
| Wonder Willis | Cudowny Willis |
| Evra The Undying | Nieśmiertelna Evra |
| Dark Deluxy | Mroczna Deluxy |
| Hulk Trooper | Żołnierz Kolos |
| Radiant Lionel / Baron Lionel | Promienny Lionel / Baron Lionel |
| Dugin(?) / Maxi / Thorne / Armand / Mirren / Midden / Thalassion | bez zmian |

## 10. Często używane zwroty

| EN | PL | Uwagi |
|---|---|---|
| Yes / No / Maybe... | Tak / Nie / Może… | |
| No thanks | Nie, dziękuję | potocznie „Nie, dzięki” |
| Thanks kindly! | Uprzejmie dziękuję! | |
| Pay [@pay] Bones? | Zapłacić [@pay] Kości? | |
| my wares | mój towar | |
| Stay calm | Spokojnie | |
| Come back (later/soon) | Wróć później / Zajrzyj jeszcze | |
| Welcome to … | Witamy w … | |
| lass / miss | dziewczyno / panienko | |
| Meens (zdrobnienie Miny) | Minka | |

## 11. Czego unikać (błędy v4/v5)

- doklejane końcówki do makr („[!Thorne]a”, „[!Evra]ę”);
- angielskie nazwy w menu przy polskich w dialogu (Septemburg/Wrzesienburg);
- „Gryzocech”, „Kości w górę”, „Kamień Kości”, „broń poboczna”, „Music Hall”, „Rina”;
- „...” zamiast „…”, proste cudzysłowy, `\r\n`;
- kalki: „Witaj” od obcego, „Panno [!Player]”, dosłowne idiomy (sea legs, old bag).

## 12. Dopisane w trakcie przekładu

| EN | PL | Gdzie / uwagi |
|---|---|---|
| Master Lionel / The Master (Furgus) | jaśnie pan Lionel / Jaśnie pan | mowa Furgusa |
| Marshal (of the Guard / of Ossex) | Marszałek (Gwardii / Ossex) | Thorne |
| Radiant Tower | Promienna Wieża | wyłączenie generatorów |
| Ossex Orphanage Wing | Skrzydło Sierocińca Ossex | |
| Spark Restorator | Odnowiciel Iskier | |
| Vitality Vest / Safety Shroud / Custom Fitting | Kamizelka Witalności / Całun Ochronny / Krój na miarę | Atelier, ulepszenia płaszcza |
| Iron Steed (rower) | Żelazny Rumak | |
| Ring Dive (Game) | Nurkowanie w Pierścieniach | Przesiane Piaski |
| Twin Thumpers | Bliźniacze Łupacze | młoty Muriel |
| The Deprived Path | Ścieżka Wyzutych | cmentarz |
| Eternal / Undying Garden | Wieczny / Nieśmiertelny Ogród | Evra |
| Goddred | Goddred (D. Goddreda) | ojciec Evry |
| Klumpy Dee | Klumpy Dee | |
| Thalassie | Thalassie | pieszczotliwie o Thalassion |
| Mite | Roztocz | pupil Skrzypiącego Roya |
| Fishing Hole / Fish Board | Łowisko / Tablica Ryb | |
| Swamp Station / Frigid Station | Stacja Bagienna / Mroźna Stacja | |
| Warp Mirror(s) | Lustra Przejścia | |
| Beastium stones | kamienie Bestium | |
| poof bushes / Poof Poofs | pufki | krzaki-sprężyny |
| Cotillion | bal debiutantek | |
| Loomers Guild | Cech Tkaczy | |
| Tenebrous Times → patrz sekcja 5 | Kurier Tenebrous | |
| Sidearm Cycler(s) | Karuzela Broni | |
| Bone Sinterer / Bonestone Sinterer | Spiekacz Kości | jedna forma |
| Bonestone Gems | Klejnoty z Kościokamienia | |
| Train Fund Machines | Skarbonki na pociąg | |
| Ura Mina / Ultimina | Ura Mina / Ultimina | modyfikatory |
| Błyskotki (wybór) | Splot Skośny, Dzban Obżartucha, Dzban Plazmy, Kradzionoid, Turniura z Miechem, Praiskra, Krzesiwo Porażenia, Kondensator Łańcuchowy, Wahadło Uniku, Pewne Podeszwy, Puder Uniku, Lejek Plazmy, Rześki Napar, Tkacz Mostów, Sączący się Organ, Rękawice Taplacza, Strzykawka Dżuli, Ognik Keri/Willow/Helio, … | ring_name_* |
| Mourndrake | Płaczragora | Odpychający Korzeń |
| Gooper / Brittle Beak / Skullker / Puli-Puli / Germlin / Flyball / Gritspitter / Beebat | Glutek / Kruchodziób / Czaszkołak / Puli-Puli / Zarazek / Lotokula / Plujżwir / Pszczelacek | e-manual |
| Ryby (Tablica Ryb) | Ryba-Duch, Skoczny Napuszek, Ryba Flagowa, Kruchopłetwa, Rybosopel, Wiroszczyp, Szczerbata Rogatnica, Mlaskacz, Krwiopaszcz, Różowooki Głuptak, Wymykacz, Gapiczerw, Przytulnica, Trąbogwiazda, Krewetkarz, Różany Koi, Beczkooki Granik Dżulowy, Plazmatyczna Skalaria | fish_* |
| Cliff and the Crawdads / Cat Choir | Cliff i Raki / Koci Chór | utwory |
| Hollower's Transcript | Świadectwo Drążaczki | napisy końcowe |
