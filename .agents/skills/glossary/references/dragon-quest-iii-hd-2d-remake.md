<!-- Glosariusz gry DRAGON QUEST III HD-2D Remake: kopia z projektu (glossary.md), 2026-11-17. Źródło prawdy pozostaje w projekcie gry; tu do startu kolejnych gier z tej serii. -->

# Glosariusz — DRAGON QUEST III HD-2D Remake

## Zasady ogólne i konwencje lokalizacyjne

1. **Ton i rejestr polszczyzny:**
   - **Dialogi i narracja:** klasyczna, barwna polszczyzna fantasy (z lekką stylizacją dworską w zamkach, gwarową/potoczną u piratów, krasnoludów i bandytów, oraz poetycką w sanktuariach i przepowiedniach). Unikamy kalek składniowych z angielskiego (np. biernych konstrukcji czy dosłownego tłumaczenia idiomów).
   - **Wiersze haiku (Jipang i kowal w Kol):** ścisłe zachowanie klasycznego układu sylabicznego **5–7–5** w każdej trójwersowej wypowiedzi.
   - **Wykrzyknienia religijne:** spójnie dostosowane do realiów uniwersum Dragon Quest (kult Bogini Rubiss i Wszechmocnej Bogini): *Na Boginię!*, *O Bogini!*, *Wielka Bogini!*, *Bogini jedna wie* (nigdy „O mój Boże” ani „Na Boga”).
   - **Interfejs, opisy i komunikaty walki:** zwięzłe, przejrzyste, w 100% spójne terminologicznie między menu (`GOP_Text_FieldMenu`, `GOP_Text_BattleMenu`), opisami (`GOP_Text_Item`, `GOP_Text_Magic`, `GOP_Text_Information`) a tabelą rzeczowników (`GOP_Text_Noun_ENGLISH`).
2. **Płeć bohatera (`{HERO}`) i lidera drużyny (`{LEADER}`):**
   - Zawsze stosujemy pełne znaczniki `<IfGender_HERO(męski,żeński,nijaki)>`, `<IfGender_LEADER(męski,żeński,nijaki)>`, `<IfGender_ACTOR(...)>` oraz `<IfGender_WORD(...)>`, obejmujące końcówki czasowników w czasie przeszłym, przymiotniki oraz rzeczowniki osobowe (np. `<IfGender_HERO(odważny bohaterze,odważna bohaterko,odważne dziecię)>`).
   - W miejscach, gdzie w oryginale brak znacznika, a wypowiedź odnosi się bezpośrednio do `{HERO}` lub `{LEADER}`, dodajemy `<IfGender_HERO(...)>` / `<IfGender_LEADER(...)>` lub stosujemy naturalną formę bezosobową/neutralną.
3. **Liczba pojedyncza vs mnoga drużyny (`<IfSolo(solo,drużyna)>`):**
   - Znacznik `<IfSolo(A,B)>` zawsze tłumaczymy w obu wariantach wraz z dopasowaniem liczby czasownika i przymiotnika (np. `<IfSolo(dotarłeś,dotarliście)>`, `<IfSolo(wędrowcze,wędrowcy)>`).
   - **Zakaz przecinków wewnątrz argumentów `<IfSolo(A,B)>`:** parser silnika `Nicola` dzieli parametry po każdym znaku `,`, dlatego wewnątrz argumentów `A` i `B` nie wolno umieszczać przecinków. Zdania złożone należy rozbijać na osobne makra `<IfSolo(...)>` lub formułować bez przecinka wewnątrz makra.
   - Angielskie *singular they/them/their* odnoszące się do pojedynczej postaci (np. Ortegi, bohatera, rekrutowanego członka drużyny w `Registration` lub pojedynczego NPC) tłumaczymy w liczbie pojedynczej właściwej dla płci tej postaci (nigdy jako bezrefleksyjne „oni/ich/im”).
4. **Nazwy własne krain, miast i postaci:**
   - **Nazwy nieprzekładalne (geograficzne i imiona):** zachowujemy w brzmieniu oryginalnym w mianowniku (`Aliahan`, `Reeve`, `Romaria`, `Portoga`, `Baharata`, `Jipang`, `Manoza`, `Tantegel`, `Alefgard`, `Lanson`, `Mur`, `Theddon`, `Edina`, `Norvik`, `Asham`, `Ibis`, `Khoryv`, `Damdara`, `Cantlin`, `Kol`, `Rimuldar`, `Lozamii`, `Grimland`, `Ortega`, `Erdrick`, `Baramos`, `Zoma`, `Rubiss`, `Ramia`, `Xenlon`), **odmieniając je naturalnie przez polskie przypadki w dialogach** (*w Aliahanie, do Aliahanu, z Romarii, w Portodze, w Baharacie, w Jipangu, za Jipangiem, w Manozie, w Tantegelu, w Alefgardzie, z Cantlina, w Cantlinie, z Ortegą, przeciw Baramosowi, w Cytadeli Zomy*).
   - **Nazwy znaczące (opisowe lokacje, lochy, wieże, przydomki):** tłumaczymy spójnie na język polski według tabeli poniżej (np. *Alltrades Abbey* → *Opactwo Wszechfachów*, *Shrine of Promise* → *Świątynia Obietnicy*, *Path of Promise* → *Ścieżka Obietnicy*, *Tower of Transcendence* → *Wieża Transcendencji*, *Maw of the Necrogond* → *Paszcza Nekrogondu*).
   - **Oznaczenia pięter na mapie:** jednolicie `1P`, `2P`, `3P`... dla pięter nadziemnych (`1F`, `2F`...) oraz `P1`..`P5` / `S1`..`S3` dla poziomów podziemnych (`B1`, `B2`...).
5. **Rzeczowniki w `GOP_Text_Noun_ENGLISH.json` i dynamiczne tagi (`<DefSgl_*>`, `<IndefSgl_*>`, `<Sgl_*>`):**
   - `SinglarNoun` (zapis małą literą dla przedmiotów pospolitych i potworów, wielką dla nazw własnych, zaklęć i zdolności; dla ksiąg i pism: `egzemplarz «Tytułu»`), `MultipleNoun` (mianownik liczby mnogiej), `ListNoun` (forma tytułowa `Wielką Literą` wyświetlana na listach w UI). Pole `GenderType` dopasowane do polskiego rodzaju gramatycznego (`MALE` / `FEMALE` / `NO`).
   - Ponieważ silnik podstawia pod `<DefSgl_I_NAME>`, `<IndefSgl_I_NAME>` i `<Sgl_I_NAME>` formę mianownikową, w szablonach walki i użycia przedmiotów dla rzeczowników żeńskich stosujemy bufor mianownikowy (np. *zapala przedmiot: `<DefSgl_I_NAME>`*, *otrzymuje nagrodę: `<IndefSgl_I_NAME>`*).

---

## 1. Postacie fabularne, bóstwa i NPC (`Characters & NPCs`)

| EN | PL | Uwagi |
|---|---|---|
| Erdrick | Erdrick | Legendarny tytuł i przydomek bohatera (`Status_Job_Hero_Roto`; odmiana: *Erdricka, Erdrickowi*) |
| Ortega | Ortega | Ojciec bohatera z Aliahanu (odmiana: *Ortegi, Ortedze, Ortegę*) |
| Mum | Mama | Matka bohatera w Aliahanie (`NPC_Name_Mother`) |
| Baramos | Baramos | Arcydemon (*Archfiend*); odmiana: *Baramosa, Baramosowi* |
| Soul of Baramos | Dusza Baramosa | Boss w podziemiach (`NPC_Name_BaramosBros`) |
| Bones of Baramos | Kości Baramosa | Nieumarła forma Baramosa (`NPC_Name_BaramosZombie`) |
| Zoma | Zoma | Władca Podziemi (*Lord of the Underworld*); odmiana: *Zomy, Zomie, Zomę* |
| Rubiss | Rubiss | Bogini-stwórczyni Alefgardu (rodzaj żeński, nieodmienne: *Sługa Rubiss, Wieża Rubiss*) |
| Ramia / Everbird | Ramia / Wieczny Ptak | Legendarny ptak z jajka w Świątyni Wiecznego Ptaka |
| Xenlon | Xenlon | Boski smok spełniający życzenia w Świątyni Prób (odmiana: *Xenlona*) |
| Dragon Queen | Smocza Królowa | Władczyni w Zamku Smoczej Królowej (`NPC_Name_DragonQueen`) |
| Grand Dragon | Wielki Smok | Ukryty boss w Jaskini Królowej (`NPC_Name_GranDragon` / `Monster_Name_Grandragon`) |
| Orochi | Orochi | Ośmiogłowy wąż z Jipangu (odmiana: *Orochiego*) |
| King Hydra | Król Hydra | Boss w Cytadeli Zomy (`Monster_Name_Kinghydra`) |
| Boss Troll | Herszt Trolli | Boss w Manozie (`NPC_Name_BossTroll` / `Monster_Name_Bosstroll`) |
| Robbin' 'Ood | Kapturzysta | Szlachetny rozbójnik z Wieży Skyfell i Jaskini Porywacza (`NPC_Name_Kandar` / `Monster_Name_Robbinood`) |
| Robbin' 'Oodlum | Zbir Kapturzysty | Podwładny Kapturzysty (`NPC_Name_KandarMinion` / `Monster_Name_Robbinoodlum`) |
| Kirk Buzzer | Kirk Buzzer | Włamywacz i rywal Kapturzysty (`NPC_Name_Bacota`) |
| Patty | Patty | Właścicielka Tawerny Patty (*Patty's Party Planning Place*) |
| Morgan Minimann | Morgan Minimann | Kolekcjoner minimedali w Aliahanie (`NPC_Name_MedalCollector`) |
| Abbot of Alltrades Abbey | Opat Opactwa Wszechfachów | Przełożony Opactwa Wszechfachów (`NPC_Name_Abbot_Dharma`) |
| Servant of Appello | Sługa Appello | Kapłan zmieniający imiona w Opactwie (`NPC_Name_Abbot_Marinan`) |
| Servant of Rubiss | Sługa Rubiss | Wróżka w Świątyni Ducha |
| High Priest | Arcykapłan | Przyszły Hargon (`NPC_Name_Hargon`) |
| Pimiko | Pimiko | Władczyni Jipangu |
| Yayoi | Yayoi | Mieszkanka Jipangu przeznaczona na ofiarę |
| Gopal | Gopal | Kupiec pieprzu z Baharaty |
| Tanaya | Tanaya | Narzeczona Gopala z Baharaty |
| Simão | Simão | Dawny towarzysz Ortegi |
| Galen | Galen | Legendarny bard z Alefgardu (`NPC_Name_Garai`) |
| Monty | Monty | Opiekun potworów z Areny Potworów |
| M.C. | Konferansjer | Prowadzący walki na Arenie Potworów (`NPC_Name_Commentator`) |
| Nordy | Nordy | Krasnolud ze wschodniej groty (odmiana: *Nordy'ego*) |
| Peredvizhnik | Pieriedwiżnik | Artysta z Grimlandu (`NPC_Name_Pokapamas`) |
| Ripper of the Rift | Rozpruwacz Szczeliny | Strażnik portalu przy wulkanie (`NPC_Name_Devil_Nile`) |
| Chiromancer | Chiromanta | Boss-czarnoksiężnik (`NPC_Name_Warlock`) |
| Dying Fire | Gasnący Ogień | Duchy przy wulkanie Nekrogond (`NPC_Name_Underworld_Guard`) |
| Garboyle | Garbul | Demon strzegący krateru wulkanu (`NPC_Name_Monster_Volcano` / `Monster_Name_Revenant`) |
| Healizah | Uzdrawiaczka | Przyjazny leczniczy szlam (`NPC_Name_Healslime`) |

---

## 2. Krainy, miasta, zamki, lochy i instytucje (`Locations & Places`)

| EN | PL | Uwagi |
|---|---|---|
| Aliahan | Aliahan | Królestwo początkowe (`Map_Place_Name_Aliahan`; odmiana: *w Aliahanie, do Aliahanu*) |
| Reeve | Reeve | Wioska na północ od Aliahanu (`Map_Place_Name_Reeve`; nieodmienne: *w Reeve, do Reeve*) |
| Promontory Passage | Przejście Przylądkowe | Podziemny tunel łączący przylądek z Wieżą Marzyciela (`Map_Place_Name_Misaki_Cave`) |
| Dreamer's Tower | Wieża Marzyciela | Wieża na zachód od Aliahanu (`Map_Place_Name_Tower_Of_Najimi`) |
| Shrine of Promise | Świątynia Obietnicy | Sanktuarium z teleportalem (`Map_Place_Name_Izanai_Shrine`) |
| Path of Promise | Ścieżka Obietnicy | Jaskinia prowadząca do Świątyni Obietnicy (`Map_Place_Name_Izanai_Cave`) |
| Romaria | Romaria | Królestwo na kontynencie (`Map_Place_Name_Romaria`, *Droga Romariańska* `Map_Place_Name_Romaria_Highroad`, *Strażnica Romariańska* `Map_Place_Name_Romaria_Checkpoint`) |
| Khoryv | Khoryv | Wioska na północ od Romarii (`Map_Place_Name_Caserb`) |
| Norvik | Norvik | Uśpiona wioska na północy (`Map_Place_Name_Noaniel`; odmiana: *w Norviku*) |
| Underground Lake | Podziemne Jezioro | Loch na zachód od Norviku (`Map_Place_Name_Underground_Lake`) |
| Faerie Village | Wioska Wróżek | Osada wróżek w lesie na zachód od Norviku (`Map_Place_Name_Elf_Village`) |
| Faerie Queen's Abode | Siedziba Królowej Wróżek | Pałac w Wiosce Wróżek |
| Skyfell Tower | Wieża Skyfell | Wieża na zachód od Khoryv (`Map_Place_Name_Shampane_Tower`) |
| Asham | Asham | Miasto kupieckie koło pustyni (`Map_Place_Name_Assalam`) |
| Ibis | Ibis | Pustynne królestwo (*Pałac Ibis*; `Map_Place_Name_Isis`) |
| Desert Shrine | Świątynia Pustyni | Kapliczka na pustyni koło Ibis (`Map_Place_Name_Desert_Shrine`) |
| Pyramid | Piramida | Starożytny grobowiec na północ od Ibis (`Map_Place_Name_Pyramid`) |
| Portoga | Portoga | Królestwo portowe (`Map_Place_Name_Portoga`, *Latarnia Morska Portoga* `Map_Place_Name_Portoga_Light_House`; odmiana: *w Portodze*) |
| Nordy's Grotto | Grota Nordy'ego | Jaskinia łącząca okolice Romarii z Baharatą (`Map_Place_Name_Norud_Cave`) |
| Baharata | Baharata | Miasto słynące z czarnego pieprzu (`Map_Place_Name_Baharata`; odmiana: *w Baharacie*) |
| Kidnapper's Cave | Jaskinia Porywacza | Jaskinia na wschód od Baharaty (`Map_Place_Name_Kidnapping`) |
| Alltrades Abbey | Opactwo Wszechfachów | Klasztor zmiany powołania (`Map_Place_Name_Alltrades_Abbey`) |
| Tower of Transcendence | Wieża Transcendencji | Wieża na północ od Opactwa Wszechfachów, w której znajdują się *«Słowa Mądrości»* (`Map_Place_Name_Garna_Tower`) |
| Mur | Mur | Portowa wioska na wschodzie, gdzie walczył Ortega (`Map_Place_Name_Muor`) |
| Lanson | Lanson | Miasto z wielką świątynią na południowym kontynencie (`Map_Place_Name_Runceel`) |
| Gaia's Navel | Pępek Gai | Samotny loch dostępny ze świątyni w Lanson (`Map_Place_Name_Navel_Earth`) |
| Jipang | Jipang | Wyspiarska kraina rządzona przez Pimiko (`Map_Place_Name_Jipang`; odmiana: *w Jipangu, z Jipangu, za Jipangiem*) |
| Orochi's Lair | Legowisko Orochiego | Wulkaniczna jaskinia w Jipangu (`Map_Place_Name_Jipang_Cave`) |
| Theddon | Theddon | Zniszczona wioska nawiedzana nocą przez duchy (`Map_Place_Name_Tedon`; odmiana: *w Theddonie*) |
| Edina | Edina | Izolowany zamek na wyspie (`Map_Place_Name_Edinbear`) |
| Shallows Shrine | Świątynia Mielizn | Sanktuarium wynurzające się po użyciu Bezdennego Garnka (`Map_Place_Name_Shallow_Water_Shrine`) |
| Fifer's Spire | Iglica Flecisty | Wieża z Fletem Echa (`Map_Place_Name_Arp_Tower`; nigdy „Iglica Fajfera”) |
| Persistence | Wytrwałość | Osada na prerii (`Map_Place_Name_Soo`) |
| {MERCHANT}burg / {WORD}burg | {MERCHANT}gród / {WORD}gród | Rozwijane miasto kupca na wschodnim wybrzeżu (`Map_Place_Name_Burg` / `Map_Place_Name_Burg_SaveData`) |
| Manoza | Manoza | Królestwo rządzone przez oszusta ze Zwierciadłem Ra (`Map_Place_Name_Samanosa`, *Jaskinia Manozy* `Map_Place_Name_South_Samanosa_Cave`) |
| Shrine of Shackles | Świątynia Kajdan | Podziemne więzienie z duszą Simão (`Map_Place_Name_Prison_Shrine`) |
| Olivia's Promontory | Przylądek Olivii | Cieśnina przeklęta przez miłość Olivii i Erica (`Map_Place_Name_Olivia_Cape`) |
| Pirates' Den | Kryjówka Piratów | Siedziba Kapitana Piratów na południowym wschodzie (`Map_Place_Name_Pirate`) |
| Lozamii | Lozamii | Samotna wyspa z obserwatorium (`Map_Place_Name_Luzami`) |
| Grimland | Grimland | Lodowa wyspa na południu (`Map_Place_Name_Greenlad`; `Hermitage` → *Pustelnia*) |
| Ghost Ship | Statek Widmo | Przeklęty okręt z *Medalionem Zakochanych* (`Map_Place_Name_Ghost_Ship`) |
| Mt. Necrogond | Góra Nekrogond | Wulkan strzeżony przez Garbula (`Map_Place_Name_Volcano`) |
| Maw of the Necrogond | Paszcza Nekrogondu | Jaskinia prowadząca przez góry do Świątyni Nekrogondu (`Map_Place_Name_Necrogond_Cave`) |
| Necrogond Shrine | Świątynia Nekrogondu | Świątynia ze Srebrną Kulą za Paszczą Nekrogondu (`Map_Place_Name_Necrogond_Shrine`) |
| Shrine of the Everbird | Świątynia Wiecznego Ptaka | Ołtarz Sześciu Kul, gdzie wykluwa się Ramia (`Map_Floor_Name_Reyamland`) |
| Baramos's Lair | Twierdza Baramosa | Zamek Arcydemona (*Sala Tronowa, Komnata Baramosa*; `Map_Place_Name_Baramos_Castle`) |
| Castle of the Dragon Queen | Zamek Smoczej Królowej | Pałac na wschód od Twierdzy Baramosa (`Map_Place_Name_Dragon_Queen`) |
| Pit of Giaga | Czeluść Giagi | Rozpadlina prowadząca do podziemnego świata (`Map_Place_Name_Giaga_Hole`) |
| Alefgard | Alefgard | Mroczny świat podziemny rządzony przez Zomę (odmiana: *w Alefgardzie*) |
| Tantegel | Tantegel | Główne królestwo Alefgardu (`Map_Place_Name_Ladutorm`, *Port Zachodni Tantegel* `Map_Place_Name_West_Ladutorm`) |
| Damdara | Damdara | Zrujnowane miasto na pustyni Alefgardu (`Map_Place_Name_Domdora`; odmiana: *w Damdarze*) |
| Cantlin | Cantlin | Otoczone murem miasto mędrców w Alefgardzie (`Map_Place_Name_Melchidor`; odmiana: *w Cantlinie, z Cantlina*) |
| Kol | Kol | Wioska z gorącymi źródłami w Alefgardzie (`Map_Place_Name_Maira`; nieodmienne: *w Kol*) |
| Rimuldar | Rimuldar | Miasto otoczone wodą na południowym wschodzie Alefgardu (`Map_Place_Name_Rimuldar`; odmiana: *w Rimuldarze*) |
| Talontear Tunnel | Tunel Szponów | Jaskinia w Alefgardzie blokująca magię (`Map_Place_Name_Brave_Cave`) |
| Quagmire Cave | Jaskinia Grzęzawisko | Podziemny tunel w Alefgardzie (`Map_Place_Name_Swamp_Cave`) |
| Craggy Cave | Skalista Jaskinia | Podwodna jaskinia w Alefgardzie (`Map_Place_Name_Rocky_Mountain_Cave`) |
| Galen's House | Dom Galena | Siedziba barda Galena w północno-zachodnim Alefgardzie (`Map_Place_Name_Garai_House`) |
| Shrine of the Dwarf | Świątynia Krasnoluda | Kapliczka rzemieślnika w Alefgardzie (`Map_Place_Name_Hobbit_Shrine`) |
| Shrine of the Spirit | Świątynia Ducha | Morska świątynia Sługi Rubiss (`Map_Place_Name_Spirit_Shrine`) |
| Tower of Rubiss | Wieża Rubiss | Wieża na wyspie w północnym Alefgardzie (`Map_Place_Name_Rubys_Tower`) |
| Sanctum | Sanktuarium | Świątynia, w której powstaje Tęczowa Kropla (`Map_Place_Name_Holy_Shrine`) |
| Zoma's Citadel | Cytadela Zomy | Finałowa twierdza Władcy Podziemi (*Ołtarz Ofiarny*; `Map_Place_Name_Zoma_Castle`) |
| Cloudsgate Citadel | Cytadela Niebiańskich Wrót | Podniebny pałac po ukończeniu wątku głównego (`Map_Place_Name_Zenith_Castle`) |
| Citadel Tower | Wieża Cytadeli | Wieża prowadząca do Świątyni Prób (`Map_Place_Name_Mysterious_Tower`) |
| Temple of Trials | Świątynia Prób | Loch post-game prowadzący do Xenlona (`Map_Place_Name_Temple_Of_Trials`) |
| Little Shrine | Mała Świątynia | Mniejsza kapliczka na mapie (`Map_Place_Name_Small_Shrine`) |
| Wayfarer's Shrine / Wayfarer's Inn / Wayfarer's Chapel | Świątynia Wędrowca / Gospoda Wędrowca / Kaplica Wędrowca | Punkty odpoczynku i teleportacji na mapie świata (`Map_Place_Name_Traveller_Shrine` / `Map_Place_Name_Traveller_Inn` / `Map_Place_Name_Traveller_Church`) |
| Teleportal Shrine | Świątynia Teleportalu | Sanktuarium z portalami podróżnymi (`Map_Place_Name_Travel_Door_Shrine`) |
| Mini Medal Manor | Dworek Minimedali | Podziemna siedziba Morgana Minimanna w Aliahanie |
| Monster Arena | Arena Potworów | Arena walk potworów w miastach |
| Patty's Party Planning Place | Tawerna Patty | Miejsce werbowania i konfiguracji drużyny (`GOP_Text_Bar`) |
| Premiere Adventurer Listing Services (PALS) | Pierwszorzędne Biuro Poszukiwaczy Przygód | Punkt rejestracji nowych towarzyszy (`GOP_Text_Registration`) |
| Rainbow's End | Bank na Końcu Tęczy | Sieć banków przechowujących złoto i przedmioty (`GOP_Text_Bank`) |

---

## 3. Profesje / Powołania (`Vocations`) i Statystyki (`Attributes`)

| EN | PL | Uwagi |
|---|---|---|
| Vocation | Powołanie | Klasa postaci (spójnie w całym UI, `Registration` i dialogach Opactwa Wszechfachów) |
| Hero | Bohater | Wyjątkowe powołanie głównej postaci (`Status_Job_Hero`) |
| Warrior | Wojownik | Powołanie walczące w zwarciu (`Status_Job_Warrior`) |
| Martial Artist | Mistrz Sztuk Walki | Szybki wojownik walczący wręcz i szponami (`Status_Job_MartialArtist`) |
| Mage | Mag | Powołanie władające magią ofensywną (`Status_Job_Mage`) |
| Priest | Kapłan | Powołanie uzdrawiające i wspierające (`Status_Job_Priest`) |
| Merchant | Kupiec | Powołanie handlowe i użytkowe (`Status_Job_Merchant`) |
| Gadabout | Wesołek | Nieprzewidywalne powołanie rozrywkowe (`Status_Job_Gadabout`) |
| Thief | Złodziej | Zwinne powołanie zwiadowcze (`Status_Job_Thief`) |
| Monster Wrangler | Poskramiacz Potworów | Nowe powołanie w HD-2D Remake (`Status_Job_MonsterTamer`) |
| Sage | Mędrzec | Zaawansowane powołanie łączące czary Maga i Kapłana (`Status_Job_Sage`) |
| Level (`Lv.`) | Poziom (`Poz.`) | Skrót w UI: `Poz.` (`FieldMenu_STATUS_PARAMNAME_11`) |
| HP / Max. HP | HP / Maks. HP | W wąskich polach UI `HP` / `Maks. HP` (`FieldMenu_STATUS_PARAMNAME_01` / `FieldMenu_STATUS_PARAMNAME_17`); w opisach tekstowych `PW` |
| MP / Max. MP | MP / Maks. MP | W wąskich polach UI `MP` / `Maks. MP` (`FieldMenu_STATUS_PARAMNAME_02` / `FieldMenu_STATUS_PARAMNAME_18`); w opisach tekstowych `PM` |
| Strength | Siła | Bazowa siła fizyczna (`FieldMenu_STATUS_PARAMNAME_09`) |
| Resilience | Wytrwałość | Bazowa odporność fizyczna (`FieldMenu_STATUS_PARAMNAME_10`) |
| Agility | Zręczność | Wpływa na kolejność tury (`FieldMenu_STATUS_PARAMNAME_05`) |
| Stamina | Witalność | Wpływa na przyrost PW (`FieldMenu_STATUS_PARAMNAME_06`) |
| Wisdom | Mądrość | Wpływa na przyrost PM i siłę zaklęć (`FieldMenu_STATUS_PARAMNAME_07`) |
| Luck | Szczęście | Wpływa na odporność na statusy i trafienia krytyczne (`FieldMenu_STATUS_PARAMNAME_08`) |
| Attack | Atak | Całkowita siła ataku z bronią (`FieldMenu_STATUS_PARAMNAME_03`) |
| Defence | Obrona | Całkowita obrona z pancerzem (`FieldMenu_STATUS_PARAMNAME_04`) |

---

## 4. Osobowości (`Personalities` — komplet 46 cech)

| EN | PL | Uwagi |
|---|---|---|
| Acrobat | Akrobata | `Status_Personality_ACROBAT` |
| Aristocrat | Arystokrata | `Status_Personality_PRINCESS` |
| Bat out of Hell | Pędziwiatr | `Status_Personality_BAT_OUT_OF_HELL` |
| Bodybuilder | Kulturysta | `Status_Personality_AMAZON` |
| Charmer | Uwodziciel | `Status_Personality_LOTHARIO` |
| Clown | Błazen | `Status_Personality_CLOWN` |
| Contrarian | Przekora | `Status_Personality_CONTRARIAN` |
| Crybaby | Beksa | `Status_Personality_CRYBABY` |
| Daredevil | Śmiałek | `Status_Personality_DAREDEVIL` |
| Daydreamer | Marzyciel | `Status_Personality_DAYDREAMER` |
| Drudge | Harownik | `Status_Personality_DRUDGE` |
| Egghead | Mózgowiec | `Status_Personality_EGGHEAD` |
| Everyman | Przeciętniak | `Status_Personality_EVERYMAN` |
| Free Spirit | Wolny Duch | `Status_Personality_FREE_SPIRIT` |
| Genius | Geniusz | `Status_Personality_GENIUS` |
| Good Egg | Poczciwiec | `Status_Personality_GOOD_EGG` |
| Gourmand | Smakosz | `Status_Personality_GOURMAND` |
| Happy Camper | Optymista | `Status_Personality_HAPPY_CAMPER` |
| Idealist | Idealista | `Status_Personality_IDEALIST` |
| Ironclad | Niezłomny | `Status_Personality_IRONCLAD` |
| Klutz | Niezdara | `Status_Personality_KLUTZ` |
| Lazybones | Leniuch | `Status_Personality_LAZYBONES` |
| Lone Wolf | Samotny Wilk | `Status_Personality_LONE_WOLF` |
| Lout | Prostak | `Status_Personality_LOUT` |
| Lucky Devil | Szczęściarz | `Status_Personality_LUCKY_DEVIL` |
| Meathead | Mięśniak | `Status_Personality_MEATHEAD` |
| Meddler | Wścibski | `Status_Personality_MEDDLER` |
| Mule | Uparciuch | `Status_Personality_MULT` |
| Narcissist | Narcyz | `Status_Personality_NARCISSIST` |
| Paper Tiger | Papierowy Tygrys | `Status_Personality_UNDETERRED` |
| Paragon | Wzór Cnót | `Status_Personality_PARAGON` (w zewnętrznym spolszczeniu błędnie „Paragon”) |
| Plugger | Pracuś | `Status_Personality_PLUGGER` |
| Scatterbrain | Roztrzepaniec | `Status_Personality_SCATTERBRAIN` |
| Show-Off | Popisowicz | `Status_Personality_SHOW-OFF` |
| Shrinking Violet | Cicha Woda | `Status_Personality_SHRINKING_VIOLET` |
| Slippery Devil | Cwaniak | `Status_Personality_SLIPPERY_DEVIL` |
| Socialite | Bywalec | `Status_Personality_SOCIALITE` |
| Sore Loser | Zrzęda | `Status_Personality_SORE_LOSER` |
| Spoilt Brat | Rozpieszczony Bachor | `Status_Personality_SPOILT_BRAT` |
| Straight Arrow | Prostolinijny | `Status_Personality_STAIGHT_ARROW` |
| Tear-Away | Rozrabiaka | `Status_Personality_TOMBOY` |
| Thug | Oprych | `Status_Personality_THUG` |
| Tough Cookie | Twardziel | `Status_Personality_TOUGH_COOKIE` |
| Vamp | Wamp | `Status_Personality_VAMP` (w opisach tekstowych również *kusicielka*) |
| Wimp | Mięczak | `Status_Personality_WIMP` |
| Wit | Bystrzak | `Status_Personality_WIT` |

---

## 5. Zaklęcia i Zdolności (`Spells & Abilities`)

*W Dragon Quest zaklęcia ofensywne dzielą się na dźwiękonaśladowcze rodziny żywiołów. Polskie nazwy zachowują stopniowanie rodzin czarów i są spójne między `GOP_Text_Noun_ENGLISH`, `GOP_Text_Magic` i `GOP_Text_Information`.*

| EN | PL | Uwagi |
|---|---|---|
| **Zaklęcia ofensywne** | | |
| Frizz / Frizzle / Kafrizz | Płomyk / Płomień / Arcypłomień | Rodzina kuli ognia — 1 cel (`Mera` / `Merami` / `Merazoma`) |
| Sizz / Sizzle / Kasizz | Żar / Pożoga / Arcypożoga | Rodzina fali ognia — grupa wrogów (`Gira` / `Begirama` / `Begiragon`) |
| Bang / Boom / Kaboom | Huk / Wybuch / Kataklizm | Rodzina eksplozji — wszyscy wrogowie (`Io` / `Iora` / `Ionazun`) |
| Crack / Crackle / Kacrack / Kacrackle | Mróz / Zamrożenie / Lodowiec / Arcylodowiec | Rodzina lodu (`Hyado` / `Hyadaruko` / `Hyadain` / `Mahyado`) |
| Woosh / Swoosh / Kaswoosh | Podmuch / Wichura / Trąba Powietrzna | Rodzina wiatru (`Bagi` / `Bagima` / `Bagikurosu`) |
| Zap / Zapple / Kazap | Iskra / Grom / Arcygrom | Rodzina błyskawic Bohatera (`Dein` / `Raidein` / `Gigadein`) |
| Whack / Thwack | Ciach / Chlast | Zaklęcia natychmiastowej śmierci (`Zaki` / `Zaraki`) |
| Kamikazee | Kamikadze | Samobójcza eksplozja (`Megante`) |
| Puff! | Smocza Przemiana | Przemiana w ziejącego ogniem smoka (`Doragoramu`) |
| **Zaklęcia leczące i wskrzeszające** | | |
| Heal / Midheal / Moreheal / Fullheal | Leczenie / Średnie Leczenie / Silne Leczenie / Pełne Leczenie | Leczenie pojedynczego celu (`Hoimi` / `Behoimi` / `Behoimu` / `Behoma`) |
| Multiheal / Omniheal | Grupowe Leczenie / Wszechleczenie | Leczenie całej drużyny (`Behomara` / `Behomazun`) |
| Squelch | Odtrucie | Usuwa truciznę (`Kiari`) |
| Tingle | Przebudzenie Zmysłów | Usuwa paraliż i sen (`Kiariku`) |
| Cock-a-Doodle-Doo | Kukuryku | Budzi śpiących towarzyszy (`Zameha`) |
| Defizzle | Odczarowanie | Zdejmuje uciszenie zaklęć (`Mahori`) |
| Sheen | Oczyszczenie | Zdejmuje klątwę (`Shanaku`) |
| Zin / Zing / Kazing | Ocuć / Wskrzeszenie / Pełne Wskrzeszenie | Rodzina wskrzeszania poległych (`Zaoraru` / `Zaori` / `Zaoriku`) |
| **Zaklęcia wsparcia i osłabiania** | | |
| Buff / Kabuff | Umocnienie / Zbiorowe Umocnienie | Zwiększa obronę (`Sukara` / `Sukuruto`) |
| Sap / Kasap | Osłabienie / Zbiorowe Osłabienie | Obniża obronę wroga (`Rukani` / `Rukanan`) |
| Oomph | Impet | Podwaja siłę ataku fizycznego (`Baikiruto`) |
| Acceleratle | Przyspieszenie | Zwiększa zręczność drużyny (`Piorimu`) |
| Deceleratle | Spowolnienie | Obniża zręczność wrogów (`Bomiosu`) |
| Insulatle | Osłona Oddechu | Chroni drużynę przed ogniem i mrozem (`Fubaha`) |
| Magic Barrier | Magiczna Bariera | Zmniejsza obrażenia od zaklęć (`Majikkubaria`) |
| Bounce | Odbicie | Odbija zaklęcia w stronę rzucającego (`Mahokanta`) |
| Dazzle | Oślepienie | Otacza wrogów iluzją obniżającą celność (`Manusa`) |
| Fizzle | Uciszenie | Blokuje rzucanie zaklęć (`Mahoton`) |
| Fuddle | Zamęt | Wywołuje dezorientację wroga (`Medapani`) |
| Snooze | Uśpienie | Usypia grupę wrogów (`Rariho`) |
| Drain Magic | Wyssanie Magii | Kradnie PM przeciwnika (`Mahotora`) |
| Blasto | Wygnanie | Zdmuchuje wroga z pola bitwy (`Bashirura`) |
| Poof | Rozproszenie | Rozpływa słabsze potwory w powietrzu (`Nihuramu`) |
| Kaclang | Żelazny Posąg | Zamienia drużynę w niezniszczalną stal (`Asutoron`) |
| Morph | Przemiana | Przybiera postać i zdolności towarzysza (`Moshasu`) |
| Hocus Pocus | Hokus Pokus | Losowy efekt magiczny (`Magic_Name_Parupunte`) |
| **Zaklęcia użytkowe (terenowe)** | | |
| Zoom | Śmig | Natychmiastowa podróż do odwiedzonych miast (`Rura`) |
| Evac | Ewakuacja | Ucieczka z lochu lub wieży (`Riremito`) |
| Holy Protection | Święta Ochrona | Odstrasza słabsze potwory (`Toherosu`) |
| Safe Passage | Bezpieczny Krok | Chroni przed trującymi bagnami i kolcami (`Toramana`) |
| Peep | Rozpoznanie | Sprawdza zawartość skrzyń i przedmiotów (`Inpasu`) |
| Snoop | Węszenie | Wskazuje pobliskie błyskotki i skarby (`Remirama`) |
| Click | Otwarcie | Otwiera wszystkie drzwi bez klucza (`Abakamu`) |
| Tick-Tock | Tik-Tak | Zmienia dzień w noc i odwrotnie (`Ranaruta`) |
| Fade | Niewidzialność | Czyni drużynę niewidzialną (`Remuoru`) |
| **Zdolności klasowe i potworów (`Abilities`)** | | |
| Gigaslash | Gigacięcie | Potężne cięcie błyskawicą Bohatera |
| Multislice | Wielocięcie | Seria cięć mieczem |
| Falcon Slash | Sokole Cięcie | Podwójny cios mieczem |
| Flame Slash / Lightning Slash / Gust Slash | Ogniste Cięcie / Piorunowe Cięcie / Wietrzne Cięcie | Cięcia żywiołowe |
| Metal Slash | Cięcie Metalu | Atak przeciw metalowym szlamom |
| Cutting Edge | Niszczące Cięcie | Potężny cios z pełnego zamachu (`Konsingiri`) |
| Double-Edged Slash | Cięcie Obosieczne | Potężny cios raniący też atakującego |
| Sword Dance | Taniec Mieczy | Czterokrotny atak taneczny |
| Mercurial Thrust | Błyskawiczne Pchnięcie | Atak wyprowadzany zawsze na początku tury |
| Pressure Pointer | Punkt Witalny | Uderzenie w czuły punkt (szansa na zgon) |
| Cop Out | Odbicie Ciosu | Paruje atak na innego wroga |
| Whipping Boy | Żywa Osłona | Zasłania wybranego towarzysza własnym ciałem |
| Forbearance | Poświęcenie | Przyjmuje na siebie ataki wymierzone w całą drużynę |
| Defending Champion | Mistrzowska Obrona | Radykalnie redukuje otrzymywane obrażenia |
| Knuckle Sandwich | Fanga w Nos | Potężny cios pięścią (w zewnętrznym spolszczeniu kalka „Kanapka z Kłykciami”) |
| Multifists | Grad Pięści | Czterokrotna seria ciosów pięściami |
| Critical Claim | Pewny Krytyk | Gwarantowane trafienie krytyczne (w zewnętrznym spolszczeniu kalka „Krytyczne Roszczenie”) |
| Double Up | Va-bank | Podwaja atak kosztem obrony (`Sutemi`) |
| Muster Strength | Skupienie Siły | Zwiększa moc następnego ataku fizycznego |
| Channel Anger | Skupienie Gniewu | Zwiększa moc następnych zaklęć ofensywnych |
| Focus Pocus | Magiczne Skupienie | Regeneruje PM co turę |
| Meditation | Medytacja | Samoleczenie Mistrza Sztuk Walki (`Meisou`) |
| Service Call | Wezwanie Usług | Przywołuje gospodę, kościół lub bank w terenie |
| Call to Arms | Wezwanie do Broni | Zdolność bojowa Kupca (`Guntaiyobi`) |
| Nose for Treasure | Nos do Skarbów | Informuje o liczbie pozostałych skarbów na mapie |
| Padfoot | Cichy Krok | Zmniejsza częstotliwość walk losowych |
| Hustle Dance | Żwawy Taniec | Taniec leczący całą drużynę |
| Kerplunk Dance | Taniec Ofiarny | Poświęca życie tancerza, by wskrzesić drużynę |
| Dodgy Dance / Weird Dance / Tap Dance | Podejrzany Taniec / Dziwny Taniec / Stepowanie | Zdolności taneczne |
| Sobering Slap / Sleepy Slap | Trzeźwiący Policzek / Usypiający Klaps | Zdolności wsparcia i statusu |
| Spooky Aura / Egg On / Whistle | Upiorna Aura / Podjudzanie / Gwizd | Zdolności Wesołka |
| Persecutter | Cios Dręczyciela | Zadaje ogromne obrażenia uśpionym/zdezorientowanym wrogom |
| Hypnowhip | Hipnobicz | Atak biczem wywołujący zamęt |
| Lashings of Love | Smagnięcie Miłości | Atak biczem paraliżujący wrogów |
| Monster Pile-On | Nawałnica Potworów | Atak zaprzyjaźnionych potworów Poskramiacza |
| Wild Side | Zew Bestii | Pozwala wykonać dwie akcje w turze (`Bisutomodo`) |
| Call of the Wild / Animal Instinct | Zew Dziczy / Zwierzęcy Instynkt | Zdolności Poskramiacza Potworów |
| Soothing Song / War Cry | Kojąca Pieśń / Okrzyk Bojowy | Zdolności obszarowe Poskramiacza |
| Disruptive Wave | Fala Rozproszenia | Znosi wszystkie wzmocnienia magiczne przeciwników (`Itetukuhadou`) |
| Fire Breath / Flame Breath / Burning Breath / Inferno / Scorch | Oddech Ognia / Ognisty Oddech / Płonący Oddech / Piekielny Żar / Spopielenie | Stopniowanie ognistych zionięć |
| Cool Breath / Chilly Breath / C-C-Cold Breath / Freezing Blizzard | Chłodny Oddech / Zimny Oddech / Z-z-zimny Oddech / Mroźna Zamieć | Stopniowanie lodowych zionięć |
| Sweet Breath / Poison Breath | Słodki Oddech / Trujący Oddech | Zionięcia wywołujące sen i truciznę |
| Lullab-Eye | Usypiające Spojrzenie | Spojrzenie usypiające wroga (`Ayasiihitomi`) |

---

## 6. Przedmioty fabularne, ekwipunek i księgi (`Key Items & Equipment`)

| EN | PL | Uwagi |
|---|---|---|
| **Przedmioty fabularne (`Important Items`)** | | |
| Thief's Key | Klucz Złodzieja | Otwiera czerwone drzwi (`Item_Name_Thiefs_Key`) |
| Magic Key | Klucz Magiczny | Otwiera niebieskie drzwi (`Item_Name_Magic_Key`; w dialogach również *magiczny klucz*) |
| Ultimate Key | Klucz Ostateczny | Otwiera zakratowane drzwi (`Item_Name_Ultimate_Key`; w dialogach również *ostateczny klucz*) |
| Red / Blue / Green / Yellow / Purple / Silver Orb | Czerwona / Niebieska / Zielona / Żółta / Purpurowa / Srebrna Kula | Sześć Kul potrzebnych do przebudzenia Ramii (`Item_Name_*_Orb`) |
| Sphere of Light | Kula Światła | Dar Smoczej Królowej osłabiający Zomę (`Item_Name_Sphere_Of_Light`) |
| Sunstone | Kamień Słońca | Ukryty w Zamku Tantegel (`Item_Name_Sunstone`) |
| Staff of Rain | Kostur Deszczu | Dar Sługi Ducha na południu Alefgardu (`Item_Name_Staff_Of_Rain`) |
| Rainbow Drop | Tęczowa Kropla | Tworzy most prowadzący do Cytadeli Zomy (`Item_Name_Rainbow_Drop`) |
| Sacred Amulet | Święty Amulet | Dar Rubiss i Znak Erdricka (`Item_Name_Sacred_Amulet` — nie mylić ze zwykłym akcesorium *Holy Talisman*) |
| Ra's Mirror | Zwierciadło Ra | Demaskuje fałszywego króla w Manozie (`Item_Name_Ras_Mirror`) |
| Mod Rod | Różdżka Przemiany | Zamienia drużynę w potwory lub krasnoludy (`Item_Name_Mod_Rod`) |
| Echo Flute | Flet Echa | Wskazuje obecność Kul (`Item_Name_Echo_Flute`) |
| Faerie Flute | Flet Wróżek | Usypia potwory i zdejmuje klątwę w Domu Galena (`Item_Name_Faerie_Flute`) |
| Lyre of Ire | Lira Gniewu | Instrument Galena przywołujący potwory (`Item_Name_Lyre_Of_Ire`) |
| Boatman's Bone | Kość Przewoźnika | Wskazuje położenie Statku Widmo (`Item_Name_Boatmans_Bone`) |
| Lovers' Locket | Medalion Zakochanych | Zdejmuje klątwę w Przylądku Olivii (`Item_Name_Lovers_Locket`) |
| Mountaincleaver | Górosiek | Miecz wrzucany do krateru Góry Nekrogond (`Item_Name_Mountaincleaver`) |
| Broken Blade | Złamane Ostrze | Przekuwane na Miecz Królów (`Item_Name_Broken_Sword`) |
| Orichalcum | Orichalkum | Legendarny metal z Damdary (`Item_Name_Orichalcum`) |
| Forging Hammer | Młot Kowalski | Młot kowala z Jipangu (`Item_Name_Hammer_Of_Gaia`) |
| Zenithium | Zenithium | Błękitny metal z Pępka Gai (`Item_Name_Blue_Metal`) |
| Words of Wisdom | «Słowa Mądrości» | Pozwala zmienić powołanie na Mędrca (`Item_Name_Words_Of_Wisdom`; `ListNoun`: `Słowa Mądrości`) |
| Guns 'n' Buns / More Guns 'n' Buns | «Spluwy i Buły» / «Jeszcze Więcej Spluw i Buł» | Czasopisma zmieniające osobowość / powołanie (`Item_Name_Naughty_Book` / `Item_Name_Very_Naughty_Book`) |
| Black Pepper | Czarny Pieprz | Towar z Baharaty dla króla Portogi (`Item_Name_Black_Pepper`) |
| Royal Missive | Królewski List | List króla Portogi dla Nordy'ego (`Item_Name_Royal_Missive`) |
| Dreamstone | Kamień Snów | Klejnot z Podziemnego Jeziora (`Item_Name_Dreamstone`) |
| Wakey Dust | Orzeźwiający Pył | Budzi mieszkańców Norviku (`Item_Name_Wakey_Dust`) |
| Wrecking Ball | Kula Wyburzeniowa | Kruszy ścianę w Przejściu Przylądkowym (`Item_Name_Wrecking_Ball`) |
| Bottomless Pot | Bezdenny Garnek | Osusza mielizny wokół Świątyni Mielizn (`Item_Name_Bottomless_Pot`) |
| Night Light | Lampka Nocna | Przedmiot zmieniający dzień w noc (`Item_Name_Night_Light`) |
| **Bronie, pancerze, akcesoria i przedmioty użytkowe** | | |
| Sword of Kings | Miecz Królów | Legendarny miecz Erdricka (`Item_Name_Sword_Of_Kings`) |
| Auroral Armour | Zbroja Zorzy | Legendarna zbroja Erdricka (`Item_Name_Auroral_Armour`) |
| Ortega's Helm / Auroral Helm | Hełm Ortegi / Hełm Zorzy | Przekuty z zenithium w krasnoludzkiej kuźni (`Item_Name_Ortegas_Helm` / `Item_Name_Light_Helm`) |
| Hero's Shield | Tarcza Bohatera | Legendarna tarcza z Jaskini Północnej (`Item_Name_Heros_Shield`) |
| Rubiss's Sword | Miecz Rubiss | Najpotężniejszy miecz post-game (`Item_Name_Rubisss_Sword`) |
| Dragonsbane Claws | Smokożercze Szpony | Szpony przeciw smokom (`Item_Name_Dragonsbane`) |
| Dragon Claws | Smocze Szpony | Szpony Mistrza Sztuk Walki (`Item_Name_Dragon_Claws`) |
| Dragontail Whip | Bicz Smoczego Ogona | Bicz zadający dodatkowe obrażenia smokom (`Item_Name_Dragontail_Whip`) |
| Zombiesbane | Pogromca Zombi | Miecz przeciw nieumarłym (`Item_Name_Zombiesbane`) |
| Falcon Blade | Sokole Ostrze | Miecz atakujący dwukrotnie (`Item_Name_Falcon_Blade`) |
| Thunderbolt Blade | Piorunowe Ostrze | Miecz rzucający Pożogę po użyciu (`Item_Name_Thunderbolt_Blade`) |
| Blizzard Blade | Ostrze Zamieci | Miecz zadający obrażenia od mrozu (`Item_Name_Blizzard_Blade`) |
| Bastard Sword | Miecz Półtoraręczny | Ciężki miecz rycerski (`Item_Name_Bastard_Sword`) |
| Sword of Ruin | Miecz Zagłady | Przeklęty miecz o wielkiej sile (`Item_Name_Sword_Of_Ruin`) |
| Double-Edged Sword | Miecz Obosieczny | Przeklęty miecz raniący właściciela (`Item_Name_Double-Edged_Sword`) |
| Godbird Sceptre / Godbird Robe / Godbird Armour | Berło Boskiego Ptaka / Szata Boskiego Ptaka / Zbroja Boskiego Ptaka | Zestaw ekwipunku Boskiego Ptaka (`Item_Name_Godbird_*`) |
| Fizzle-Retardant Suit | Strój Odporny na Uciszenie | Chroni przed zaklęciem *Uciszenie* (`Item_Name_Fizzle_Retardant_Suit`) |
| Glombolero | Lepkie Bolero | Szata zmniejszająca koszt PM zaklęć o połowę (`Item_Name_Glombolero`) |
| Doh-hican | Irokez | Nakrycie głowy (`Item_Name_Doh_Hican`) |
| Dummy | Smoczek | Akcesorium dziecięce (`Item_Name_Pacifier` — w zewnętrznym spolszczeniu błędnie „Manekin”) |
| Holy Talisman | Święty Talizman | Akcesorium ochronne (`Item_Name_Holy_Symbol_Of_Amulet` — nie mylić z fabularnym *Świętym Amuletem*) |
| Slime Earrings | Szlamowe Kolczyki | Akcesorium (`Item_Name_Slime_Earrings`) |
| Agility Gilet / Agility Ring | Kamizelka Zręczności / Pierścień Zręczności | Ekwipunek zwiększający Zręczność (`Item_Name_Agility_Gilet` / `Item_Name_Agility_Ring`) |
| Oomph Powder | Proszek Impetu | Przedmiot bojowy nakładający *Impet* (`Item_Name_Oomph_Powder`) |
| Mini Medal / Grand Medal | Minimedal / Wielki Medal | Przedmioty kolekcjonerskie (`Item_Name_Small_Medal` / `Item_Name_Golden_Medal`) |
| Seed of Strength / Defence / Agility / Stamina / Wisdom / Luck / Life / Magic | Nasiono Siły / Obrony / Zręczności / Witalności / Mądrości / Szczęścia / Życia / Magii | Przedmioty trwale podnoszące statystyki (`Item_Name_Seed_Of_*`) |

---

## 7. Potwory (`Monsters` — wybrane nazwy ikoniczne)

| EN | PL | Uwagi |
|---|---|---|
| Slime | Szlam | Ikoniczny potwór serii (`Monster_Name_Slime`; l.mn. *szlamy*) |
| She-Slime | Szlamica | Pomarańczowy szlam (`Monster_Name_Sheslime`; l.mn. *szlamice*) |
| Bubble Slime | Bąbelkowy Szlam | Trujący szlam (`Monster_Name_Bubbleslime`) |
| Healslime / Cureslime | Leczniczy Szlam / Uzdrawiający Szlam | Szlamy leczące (`Monster_Name_Healslime` / `Monster_Name_Cureslime`) |
| Shell Slime / Seaslime | Skorupowy Szlam / Morski Szlam | Szlamy morskie (`Monster_Name_Shellslime` / `Monster_Name_Seaslime`) |
| Metal Slime | Metalowy Szlam | Szlam dający dużo PD (`Monster_Name_Metalslime`) |
| Liquid Metal Slime | Płynny Metalowy Szlam | Rzadki szlam dający ogromną liczbę PD (`Monster_Name_Liquidmetalslime`) |
| Chimaera | Chimera | Skrzydlaty potwór (`Monster_Name_Chimaera`) |
| Stark Raven | Szalony Kruk | Gra słów *stark raving mad* (`Monster_Name_Starkraven`; w zewnętrznym spolszczeniu błędnie „surowy kruk”) |
| Bunicorn | Królikorożec | Królik z rogiem (`Monster_Name_Bunicorn`) |
| Restless Armour | Niespokojna Zbroja | Ożywiony pancerz (`Monster_Name_Restlessarmour`) |
| Cannibox / Mimic / Pandora's Box | Skrzyniożerca / Mimik / Puszka Pandory | Potwory-pułapki w skrzyniach (`Monster_Name_Cannibox` / `Monster_Name_Mimic` / `Monster_Name_Pandoras_Box`) |
| Bag o' Laughs / Goodybag | Worek Śmiechu / Sakiewnik | Ożywione sakwy (`Monster_Name_Bagolaughs` / `Monster_Name_Goodybag`) |
| Walking Corpse / Ghoul | Chodzący Trup / Ghul | Nieumarli (`Monster_Name_Walkingcorpse` / `Monster_Name_Ghoul`) |
| Troll / Boss Troll / Terror Troll | Troll / Herszt Trolli / Troll Grozy | Rodzina trolli (`Monster_Name_Troll` / `Monster_Name_Bosstroll` / `Monster_Name_Terrortroll`) |
| Robbin' 'Ood / Robbin' 'Oodlum | Kapturzysta / Zbir Kapturzysty | Spójnie z tabelą NPC (`Monster_Name_Robbinood` / `Monster_Name_Robbinoodlum`) |
| Garboyle | Garbul | Spójnie między potworem a NPC przy wulkanie (`Monster_Name_Revenant`) |
| Heedoo Voodoo | Heedoo Voodoo | Szaman voodoo (`Monster_Name_Heedoovoodoo`) |
| Imp / Minidemon | Chochlik / Minidemon | Małe demony (`Monster_Name_Imp` / `Monster_Name_Minidemon`) |
