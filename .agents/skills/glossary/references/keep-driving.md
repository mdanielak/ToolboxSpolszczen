<!-- Glosariusz gry Keep Driving: kopia z projektu (STYLE_GUIDE.md), 2026-11-02. Źródło prawdy pozostaje w projekcie gry; tu do startu kolejnych gier z tej serii. -->

# Style guide — polskie tłumaczenie

## Ton i forma

- Pisz naturalnie, zwięźle i w duchu niezależnej gry o podróży samochodem; unikaj nadmiernie urzędowego tonu.
- Stosuj konsekwentny bezpośredni zwrot do gracza. Wybraną formę (np. „naciśnij”, „wybierz”) stosuj w całym UI.
- Skracaj teksty przycisków i etykiet, zanim zmienisz ich znaczenie. Sprawdzaj zawijanie oraz obcięcie w UI.

## Elementy techniczne

- Zachowuj bez zmian tokeny, w tym `\n`, `§...`, `%t`, `%t%`, `%nazwa` oraz techniczne tagi `[...]` (kolory, sprite’y, fonty, kontrolery i regiony).
- Treść w zwykłych nawiasach kwadratowych może podlegać tłumaczeniu, gdy komentarz mówi `Square brackets are rendered`; dotyczy to m.in. `prompt_button_yes`, `prompt_button_no`, `prompt_button_close`.
- Nie zmieniaj klucza, komentarza, metadanych ani kolejności kolumn. Status opisuje etap pracy, nie zastępuje kontroli jakości.

## Rodzaj i spójność

- Unikaj form zależnych od płci gracza, jeśli możliwa jest neutralna konstrukcja.
- Gdy rodzaj jest konieczny, odnotuj decyzję i sprawdź ją w kontekście dialogu.

## Decyzje terminologiczne do uzupełnienia

| Angielski termin / klucz | Polska decyzja | Uwagi i kontekst |
| --- | --- | --- |
| Energy | energia | Zasób gracza. |
| Gas | paliwo | Zasób samochodu; w tokenach automatycznej podmiany zachować `gas`. |
| Cash / money | gotówka | W tokenach automatycznej podmiany zachować `money`. |
| Durability | wytrzymałość | Stan samochodu; zachować `durability`/`Durability`, gdy wymaga tego komentarz. |
| Threat | zagrożenie | W tokenach automatycznej podmiany zachować `threat`. |
| Skill | umiejętność | `Skills`: „Umiejętności”. |
| Trait | cecha | `Traits`: „Cechy”. |
| Trunk | bagażnik | Ekwipunek samochodu. |
| Journal | dziennik | Menu umiejętności i cech. |
| Quest / task | zadanie | Stosować naturalnie zależnie od kontekstu UI. |
| Hitchhiker | autostopowicz | W bardzo krótkiej etykiecie dopuszczalne „AUTOSTOP”. |
| Garage | warsztat | Miejsce naprawy i modyfikacji auta. |
| The Hiker | Wędrowiec | Nazwa roli/postaci. |
| The Bride | Panna Młoda | Nazwa roli/postaci. |
| The Convict | Skazaniec | Nazwa roli/postaci. |
| The Kid | Dzieciak | Nazwa roli/postaci. |
| The Suit | Typ w garniturze | Nazwa roli/postaci; do potwierdzenia w dialogach. |
| The Songwriter | Autor Piosenek | Nazwa roli/postaci; do potwierdzenia w dialogach. |
| Swift | Szybka | Typ/cecha umiejętności; forma zgodna z „umiejętność”. |
| Relax | Odpocznij | Nazwa umiejętności. |
| Have a Go | Spróbuj | Nazwa umiejętności. |
