<!-- Glosariusz gry Pokémon Brilliant Diamond (uDPRE): kopia z projektu (glossary.md), 2026-11-02. Źródło prawdy pozostaje w projekcie gry; tu do startu kolejnych gier z tej serii. -->

# Glosariusz EN → PL

Decyzje użytkownika (2026-11-01):

* **nazwy Pokémonów: zostają po angielsku** (`Pikachu`, `Bidoof`, `Bibarel`)
* **nazwy ruchów: polskie nazwy według Pokémon Wiki**, pisownia i wielkie litery ze źródła; bez skracania 32 nazw dłuższych niż 18 znaków. Dla niepotwierdzonego `Gigaton Hammer` pozostaje dotychczasowe `Gigatonowy Młot`.
* **nazwy przedmiotów: polskie propozycje z `docs/item-name-proposals/` po poprawkach review**; cała rodzina `Ball` pozostaje po angielsku, podobnie nazwy Pokémonów i kody TM/HM/TR.
* **nazwy miejscowości i regionów: po angielsku** (`Twinleaf Town`, `Sandgem Town`, `Hearthome City`,
  `Celestic Town`, `Spear Pillar`, `Sinnoh`) — spójne z mapą, szyldami i nazwami w Pokédexie

Arkusze `ss_wazaname` i `ss_itemname*` są w `translation/pl/`. Warianty EN i PL muszą być budowane osobno; katalog twardych odniesień jest w `docs/WARIANTY_TWARDYCH_NAZW.json`.

## Terminy bazowe

| EN | PL | Uwagi |
|---|---|---|
| Pokémon | Pokémon | nieodmieniane |
| Trainer | Trener / Trenerka | zależnie od płci postaci |
| Pokédex | Pokédex | |
| Gym Leader | Lider / Liderka Sali | |
| Elite Four | Elitarna Czwórka | |
| Champion | Mistrz / Mistrzyni | |
| Pokémon Center | Centrum Pokémon | |
| Poke Ball | Poké Ball | pisownia jak w EN |
| move | ruch | |
| ability | zdolność | |
| held item | trzymany przedmiot | |
| Wild Pokémon | dziki Pokémon | |
| Battle | Walka | |
| Trainer Battle | Walka z trenerem | |
| Confusion (stan) | Dezorientacja | W komunikatach i opisach mechaniki: `zdezorientowany`, `zdezorientować`. Nazwy ruchów `Confusion` i `Confuse Ray` pozostają zgodne z Pokémon Wiki: `Konfuzja`, `Mylący Promień`. |

## Zasady tłumaczenia

1. **Znaczniki** `{T0}`…`{T18}`, `\0`, `\n`, `\e`, tagi `<color=…>` — kopiujemy **bez zmian**, w tej samej liczbie.
   `tools/build_import.py` waliduje to automatycznie.
2. **`\0`** to granica słowa (zawijanie / „battle one-line") — nie usuwamy, nie dodajemy.
3. **Długość**: polski jest zwykle 10–20% dłuższy; `strWidth` jest przeliczany, ale `maxWidth` etykiety
   (pole `w` w plikach EN) ogranicza miejsce — przy ciasnych UI skracamy.
4. **Zwracanie się do gracza**: forma „ty", czasowniki w 2. os. l. poj. (`Wciśnij`, `Wybierz`).
5. **Odmiana nazw Pokémonów**: nieodmieniane („użyj Pikachu", nie „Pikachua").
6. **Wielkie litery w UI**: etykiety przycisków wielkimi literami (`WSTECZ`, `TAK`, `NIE`), zdania normalnie.

## Decyzje zapisane w trakcie

| Data | Decyzja |
|---|---|
| 2026-11-01 | Pokémony EN; ruchy według polskiej Pokémon Wiki; przedmioty PL z wyjątkiem Ball i kodów TM/HM/TR. |
| 2026-11-01 | „YOUR MONEY" → „PIENIĄDZE" (skrócenie po teście ekranu). |
| 2026-11-01 | „Height/Weight/Type/Habitat" → „Wzrost/Waga/Typ/Siedlisko" |
