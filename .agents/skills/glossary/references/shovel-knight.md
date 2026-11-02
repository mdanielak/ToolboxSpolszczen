<!-- Glosariusz gry Shovel Knight: Treasure Trove: kopia z projektu (glossary.md), 2026-11-02. Źródło prawdy pozostaje w projekcie gry; tu do startu kolejnych gier z tej serii. -->

# Glosariusz — Shovel Knight: Treasure Trove (EN → PL)

## 1. Zasady ogólne, ton i głosy postaci
- **Styl ogólny:** Baśniowo-rycerska przygoda z humorem, nawiązaniami do klasycznych gier 8-bitowych i wyrazistymi głosami postaci.
- **Makra mówców (`[!E]`, `[!KK]`, itd.) i makra fleksyjne Body Swap (`[ShoK]him`, `[E|his]her`):**
  - W przypadkach zależnych (dopełniacz, celownik, biernik, narzędnik, miejscownik) zastępuj `[!Speaker]` odmienioną nazwą w odpowiednim tagu koloru (np. `[!E]` → `<f cn=en>Zaklinaczki</f>` lub `<f cn=en>Zaklinaczkę</f>`, `[!KK]` → `<f cn=kk>Króla Rycerza</f>`), dokładnie tak jak w oficjalnych tłumaczeniach gry (DE/RU).
  - W mianowniku możesz zachować `[!Speaker]` lub użyć `<f cn=...>...</f>`.
  - Makra wróżek `[!Fairy_*]` (np. `[!Fairy_ShoK]`) **muszą pozostać bez zmian** w tekście.
  - Angielskie makra zaimkowe Body Swap (`[ShoK]him`, `[E|his]her`, `[KK]king`, `[ShoK|gal]man`) **zawsze zastępuj naturalnym polskim słowem** (bez nawiasów kwadratowych).
- **Charakterystyka głównych postaci:**
  - **Łopatowy Rycerz (Shovel Knight):** Szlachetny, prostolinijny, nieco archaiczny i podniosły rycerz („Za łopatocerskość!”, „Stawaj do walki!”, „Cna damo”).
  - **Rycerz Zarazy (Plague Knight):** Szalony, przebiegły, sarkastyczny alchemik, chichoczący (`Hee hee hee` → `Hihihi` / `Hehehe`), w głębi serca nieśmiały wobec Mony.
  - **Upiorny Rycerz (Specter Knight):** Ponury, szorstki, tragiczny żniwiarz na służbie Zaklinaczki („Głupcze”, „Zejdź mi z drogi”).
  - **Król Rycerz (King Knight):** Próżny, pompatyczny, samolubny uzurpator i maminsynek, używający kwiecistych, pseudokrólewskich zwrotów („Poddani!”, „Plebsie”, „Dekadencja!”).

---

## 2. Kampanie i tryby gry

| EN | PL | Uwagi |
|---|---|---|
| Shovel Knight: Treasure Trove | Shovel Knight: Treasure Trove | Tytuł zbiorczy wydania bez zmian |
| Shovel of Hope | Łopata Nadziei | Kampania Shovel Knighta (`<f cn=sk>`) |
| Plague of Shadows | Plaga Cieni | Kampania Plague Knighta (`<f cn=plk>`) |
| Specter of Torment | Upiór Udręki | Kampania Specter Knighta (`<f cn=spk>`) |
| King of Cards | Król Kart | Kampania King Knighta (`<f cn=kk>`) |
| Shovel Knight Showdown / Showdown | Shovel Knight: Starcie / Starcie | Tryb bitewny |
| Challenge Mode | Tryb wyzwań | Menu główne |
| Body Swap | Zamiana ciał | Tryb zmiany płci/wyglądu postaci |

---

## 3. Rycerze i główne postacie (`speakers.json`, dialogi, menu)

| EN | PL | Uwagi |
|---|---|---|
| Shovel Knight | Łopatowy Rycerz | Tag `<f cn=sk>`, kod `ShoK` |
| Shield Knight | Tarczowa Rycerka | Tag `<f cn=shk>`, kod `ShK` |
| Black Knight | Czarny Rycerz | Tag `<f cn=bk>`, kod `BK` |
| The Enchantress | Zaklinaczka | Tag `<f cn=en>`, kod `E` (`The Enchanter` w Body Swap → `Zaklinacz`) |
| Order of No Quarter / The Order | Zakon Bez Litości / Zakon | Tag `<f cn=onq>` |
| King Knight | Król Rycerz | Tag `<f cn=kk>`, kod `KK` (`Queen Knight` → `Królowa Rycerka`, `Monarch Knight` → `Monarcha Rycerz`) |
| Specter Knight | Upiorny Rycerz | Tag `<f cn=spk>`, kod `SpK` |
| Plague Knight | Rycerz Zarazy | Tag `<f cn=plk>`, kod `PlK` |
| Treasure Knight | Skarbowy Rycerz | Tag `<f cn=trk>`, kod `TrK` |
| Mole Knight | Kreci Rycerz | Tag `<f cn=mk>`, kod `MK` |
| Polar Knight | Polarny Rycerz | Tag `<f cn=pok>`, kod `PoK` |
| Tinker Knight | Majster Rycerz | Tag `<f cn=tik>`, kod `TiK` |
| Propeller Knight | Śmigłowy Rycerz | Tag `<f cn=prk>`, kod `PrK` |
| Baz | Baz | Wędrowny wojownik z biczem (`<f cn=tik>Baz</f>`) |
| Reize / Dark Reize | Reize / Mroczny Reize | Tag `<f cn=red>` / `<f cn=purple>` |
| Phantom Striker | Widmowy Gromowładca | Tag `<f cn=blue>` |
| Mr. Hat | Pan Kapelusz | Tag `<f cn=yellow>` |
| Liquid Samurai | Płynny Samuraj | Tag `<f cn=purple>` |
| Goldarmor | Złotopancerny | Tag `<f cn=kk>` |
| Mona | Mona | Alchemiczka (`<f cn=mona>`) |
| Donovan | Donovan | Dawne imię Upiornego Rycerza |
| Luan | Luan | Towarzysz Donovana |
| Cael | Cael | Ojciec Reize'a |
| Mom / Pridemoor Mom | Mama | Matka Króla Rycerza |
| King Pridemoor | Król Pridemoor | Prawowity władca Pridemoor |
| Troupple King | Król Jabłoryb | Tag `<f cn=red>` |
| Troupple / Troupples | Jabłoryb / Jabłoryby | Połączenie pstrąga (trout) i jabłka (apple) |
| Troupple Acolyte | Akolita Jabłoryba | Wyznawca Króla Jabłoryb (`<f cn=red>`) |
| Chester | Chester | Handlarz w kufrze (`<f cn=blue>Chester</f>`) |
| Gastronomer | Gastronom | Kucharz ulepszający zdrowie (`<f cn=red>`) |
| Magicist | Magikczka / Mistrzyni Magii | W Shovel of Hope (`<f cn=blue>Mistrzyni Magii</f>`) |
| Armorer | Płatnerz | Kowal zbroi (`<f cn=red>`) |
| Shovel Smith | Łopatokowal | Kowal ulepszający ostrze łopaty (`<f cn=green>`) |
| Goatician | Kozmetyczka | Gra słów: Goat + Beautician (`<f cn=tik>`) |
| Goatarmorer | Kozpłatnerz | Gra słów: Goat + Armorer (`<f cn=orange>`) |
| Bard | Bard | Muzyk zbierający arkusze nut (`<f cn=orange>`) |
| Croaker | Kumkacz | Żabi opowiadacz sucharów |
| Toader | Ropuch | Marudny żabi mieszkaniec (`<f cn=green>`) |
| Grandma Swamp | Babcia z Bagien | Wiedźma wróżąca ze statystyk |
| Percy | Percy | Katapultujący koń-naukowiec (`<f cn=blue>`) |
| Oolong | Oolong | Alchemik-mentor |
| Manny | Manny | Asystent w Miksturium |
| Red | Red | Szkielet w Wieży Losu |
| Missy | Missy | Złodziejka zbierająca czerwone czaszki |
| HorBS / Horace | Horace | Rycerz pilnujący schodów w Wieży |
| Cooper | Bednarz | Postać w beczce na pokładzie (`<f cn=mk>`) |
| Vicar of Vigor | Wikariusz Wigoru | Ulepsza wigor Króla Rycerza (`<f cn=vgr>`) |
| Spinwulves / Terrorpin | Wilkołapki / Grozożółw | Wierzchowce Polarnego i Czarnego Rycerza |
| Beeto | Żukol | Podstawowy żuk-przeciwnik |
| Blorb / Blazorb | Glutek / Płomienioglut | Szlamowi przeciwnicy |
| Birder / King Birder | Ptasznik / Król Ptasznik | Ptasi przeciwnicy i sędzia |
| Propeller Rat | Śmigłoszczur | Latający szczur |

---

## 4. Krainy i lokacje

| EN | PL | Uwagi |
|---|---|---|
| The Valley | Dolina | Główna kraina gry |
| Plains / Plains of Passage | Równiny / Równiny Przejścia | Pierwszy etap |
| Village / Armor Outpost | Wioska / Przyczółek Płatnerzy | Miasta na mapie |
| Pridemoor Keep | Twierdza Pridemoor | Zamek Króla Rycerza |
| Lich Yard | Cmentarzysko Licza | Etap Upiornego Rycerza |
| Explodatorium | Eksplodatorium | Laboratorium Rycerza Zarazy |
| Iron Whale | Żelazny Wieloryb | Okręt podwodny Skarbowego Rycerza |
| Lost City | Zaginione Miasto | Podziemia Kreciego Rycerza |
| Clockwork Tower | Zegarowa Wieża | Fabryka Majstra Rycerza |
| Stranded Ship | Uwięziony Okręt | Lodowiec Polarnego Rycerza |
| Flying Machine | Latająca Machina | Sterowiec Śmigłowego Rycerza |
| Tower of Fate | Wieża Losu | Siedziba Zaklinaczki (`<f cn=tof>`) |
| Hall of Champions | Sala Czempionów | Nawiedzony dwór |
| Troupple Pond | Staw Jabłoryba | Siedziba Króla Jabłoryb |
| Potionarium | Miksturium | Kryjówka Rycerza Zarazy |
| Glidewing | Ślizgoskrzydły | Sterowiec Króla Rycerza |
| House of Joustus / Cavern / Crag / Tower of Joustus | Dom / Pieczara / Grań / Wieża Potyczki | Domy karciane w King of Cards |
| Mirror of Fate | Zwierciadło Losu | W kampanii Showdown (`<f cn=tof>`) |

---

## 5. Kluczowe pojęcia, przedmioty i mechaniki

| EN | PL | Uwagi |
|---|---|---|
| Shovelry / Code of Shovelry | Łopatocerskość / Kodeks Łopatocerskości | Gra słów: Chivalry + Shovel |
| Shovel Blade | Łopatowe Ostrze | Broń Łopatowego Rycerza |
| Shovel Drop | Skok na łopacie | Podstawowy atak w dół |
| Charge Handle / Charge Slash | Rękojeść Ładowania / Ładowane Cięcie | Ulepszenie łopaty |
| Trench Blade | Ostrze Okopowe | Ulepszenie łopaty |
| Drop Spark | Iskra Skoku | Ulepszenie łopaty |
| Relic / Relics | Relikt / Relikty | Przedmioty magiczne w Shovel of Hope |
| Arcana | Arkana | Przedmioty magiczne w Plague of Shadows |
| Curio / Curios | Kuriozum / Kurioza | Przedmioty magiczne w Specter of Torment |
| Heirloom / Heirlooms | Regalia | Przedmioty w King of Cards |
| Phase Locket | Fazowy Medalion | Relikt |
| Flare Wand | Różdżka Rozbłysku | Relikt |
| Chaos Sphere | Sfera Chaosu | Relikt |
| Dust Knuckles | Pyłowe Kastety | Relikt |
| Throwing Anchor | Kotwica do Rzucania | Relikt |
| Alchemy Coin | Alchemiczna Moneta | Relikt |
| Mobile Gear | Ruchoma Zębatka | Relikt |
| War Horn | Róg Wojenny | Relikt |
| Propeller Dagger | Śmigłowy Sztylet | Relikt |
| Fishing Rod | Wędka | Relikt |
| Troupple Chalice | Kielich Jabłoryba | Relikt |
| Ichor | Ichor | Napój z Kielicha Jabłoryba |
| Cipher Coin / Cipher Coins | Szyfrowa Moneta / Szyfrowe Monety | Znajdźki w Plague of Shadows |
| Bomb Burst | Bombowy Zryw | Główna mechanika skoku Rycerza Zarazy |
| Vat | Kadź | Platforma pod stopami (Arcana) |
| Red Skull / Red Skulls | Czerwona Czaszka / Czerwone Czaszki | Znajdźki w Specter of Torment |
| Dash Slash | Cięcie w Pędzie | Główny atak Upiornego Rycerza |
| Darkness / Will | Mrok / Wola | Zasoby w Specter of Torment |
| Merit Medal / Merit Medals | Medal Zasługi / Medale Zasługi | Znajdźki w King of Cards |
| Shoulder Bash | Szarża Barkiem | Główny atak Króla Rycerza |
| Vigor | Wigor | Zasób energii w King of Cards (`<f cn=vgr>`) |
| Joustus | Potyczka | Gra karciana w King of Cards (`<f cn=jst>Potyczka</f>`) |
| Joustus Judge | Sędzia Potyczki | Bossowie karciani (`<f cn=jst>`) |
| Gem Sweep | Zgarnięcie klejnotów | Termin z Potyczki |
| Music Sheet / Music Sheets | Arkusz nut / Arkusze nut | Znajdźki dla Barda |
| Meal Ticket / Meal Tickets | Kupon na posiłek / Kupony na posiłek | Dla Gastronoma |
| Feats | Wyczyny | Osiągnięcia w grze |
| New Game+ | Nowa Gra+ | Tryb po ukończeniu gry |
