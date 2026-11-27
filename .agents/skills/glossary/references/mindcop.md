<!-- Gra: Mindcop | Wersja: 0.9 | Data: 2026-11-27 -->

# Glosariusz — Mindcop

## Zasady ogólne

- **Realia i styl:** Kameralny kryminał detektywistyczny z nutą absurdu i czarnego humoru, osadzony na odizolowanym obozie kempingowym **Obóz Krateru Merrylin** (*Merrylin Crater Camp*) niedaleko miasteczka **Thymevale**. Dialogi potoczne, naturalne i żywe; przesłuchania oraz notatki rzeczowe; zróżnicowany rejestr (`ty` vs `pan`/`pani`) dopasowany do wieku, roli i dystansu postaci.
- **Zasady nazw własnych i odmiany:**
  - Wyjątek spolszczony: `Rebecca` → **Rebeka** (konsekwentnie w dialogach i etykietach UI: *Rebeki, Rebece, Rebekę, Rebeką*).
  - Pozostałe imiona i nazwiska zachowują oryginalną pisownię i odmieniają się zgodnie z polską gramatyką:
    - apostrof przy niemym wygłosie: `Gabe` → *Gabe'a, Gabe'owi, Gabe'em, o Gabie*; `Cade` → *Cade'a, Cade'owi, o Cadzie* (albo nieodm. po tytule: *panie Cade*); `Zachory` → *Zachory'ego, Zachory'emu*;
    - bez apostrofu: `Adam` → *Adama*, `Sean` → *Seana*, `Paul` → *Paula*, `Eliot` → *Eliota, o Eliocie*, `Reuben` → *Reubena, o Reubenie*, `Josh` → *Josha, Joshem*, `Joshua` → *Joshui*, `Gabriel` → *Gabriela*, `Kenneth` → *Kennetha, Kennethie*, `Bartley` → *Bartleya, Bartleyu*, `Benji` → *Benjiego, Benjim*, `Goodman` → *Goodmana* (m.) / *Goodman* (ż.), `Linda` → *Lindy, Lindzie, Lindę, Lindą*, `Olivia` → *Olivii, Olivią*, `Elisa` → *Elisy, Elisie*, `Kaia` → *Kai, Kaię, Kaią* (nie `Kaii`), `Zach` → *Zacha, o Zachu*;
    - nieodmienne: `Alex` (ż.), `Robin` (ż.), `Marry` (ż.), `Gracie` (ż.), `DeSanto`, `Belcourt`, `Donovan` (albo *Donovana* m.), `Blair` (albo *Blaira* m.), `Suco`, `Sayson`, `Harton`, `Shining`, `Gray` (albo *Graya* m.), `Thymevale`, `Merrylin`.
- **Format i tokeny:** Godziny zapisujemy z dwukropkiem (`19:00`, `22:30`); zachowujemy tokeny sterowania (`[INTERACT]`, `[MOVE1]`, `[MOVE2]`, `[INSPECT]`, `[INSPECTINTERACT]`, `[INSPECTVISION]`, `[NOTES]`, `[STUFF]`, `[RUN]`, `[DELETE]`, `[BRAINSURFLEFT]`, `[BRAINSURFRIGHT]`) oraz `\n`. W korpusie stosujemy proste `"` i `...` (ze względu na `font_secret`/pierwotne atlasy) oraz `-`.

## Postacie

| Postać | Rodzaj | Do gracza / do innych | Ton | Odmiana |
|---|---|---|---|---|
| Mindcop (MC) | m | gracz; do Lindy, Kennetha, Marry i młodszych na „ty”; do starszych i nieznajomych w przesłuchaniu na „pan/pani” (Gabe, Eliot, Paul, Robin, Benji, Olivia, Alex) | ekscentryczny, przenikliwy, momentami teatralny i ironiczny | Mindcopa, Mindcopowi, Mindcopem; MC (nieodm.) |
| Linda | ż | ty (do Mindcopa mówi „MC” lub po prostu na „ty”); do świadków rzeczowo | opanowana, empatyczna, spostrzegawcza (synestezja: widzi kolory głosów) | Lindy, Lindzie, Lindę, Lindą |
| Kenneth Bartley (funkcjonariusz Bartley) | m | ty (do Mindcopa na „ty”, podziwia go) / gracz do niego „funkcjonariuszu Bartley” lub na „ty” | nerwowy, niepewny, uczynny; 40 lat, policjant z Thymevale | Kennetha Bartleya, funkcjonariuszu Bartley(u) |
| Marry Sayson | ż | ty / wy (do Mindcopa i Lindy swobodnie, koleżeńsko) | profesjonalna, sympatyczna; technik kryminalistyki | Marry Sayson (nieodm.) |
| Joshua „Josh” Donovan | m | ty / wy (od razu proponuje mówić sobie „Josh”) | uprzejmy, gładki, biznesowy; 31 lat, właściciel MCC, mieszka w stolicy | Joshui / Josha, Joshem, Donovan(a) |
| Adam Gray | m | ty / wy (luźniejszy, bezpośredni) | emocjonalny, nieco spięty; 37 lat, barman i organizator wydarzeń, chłopak/współlokator Rebeki | Adama, Adamem, Adamie; Gray(a) |
| Sean DeSanto (Sean Shining) | m | ty / wy (luźny, pewny siebie) | nonszalancki, tajemniczy; 32 lata, kierownik sklepu z pamiątkami i wycieczek, brat bliźniak Rebeki | Seana, Seanem, o Seanie; DeSanto / Shining (nieodm.) |
| Olivia Belcourt | ż | pan (do Mindcopa na „pan”) / Mindcop do niej na „pani” | zdystansowana, ostrożna, elegancka; 30 lat, dziewczyna Seana, pracuje w Thymevale | Olivii, Olivią; Belcourt (nieodm.) |
| Gabriel „Gabe” Cade | m | pan (wzajemnie z Mindcopem na „pan”) | stanowczy, szorstki, dumny, staroświecki; 63 lata, założyciel MCC, ojciec Eliota, wujek Reubena | Gabriela / Gabe'a, Gabe'em, o Gabie; Cade'a, panie Cade |
| Eliot Cade | m | pan (wzajemnie na „pan” w całym bloku) | rzeczowy, powściągliwy, spięty; księgowy MCC, syn Gabe'a, mąż Elisy | Eliota, Eliotem, o Eliocie; Cade'a, panie Cade |
| Reuben Blair | m | ty / pan (w rozmowie bywa zdenerwowany, czasem „panie władzo”) | nerwowy, nieśmiały, zakochany w Alex; 24 lata, pracuje w barze, siostrzeniec Gabe'a | Reubena, Reubenem, o Reubenie; Blair(a) |
| Paul Goodman | m | pan (wzajemnie z Mindcopem na „pan”) | zagubiony, osłabiony (choroba), łagodny; adopcyjny ojciec Rebeki, mąż Robin | Paula, Paulem; Goodmana |
| Robin Goodman | ż | pani / pan (wzajemnie z Mindcopem na „pan/pani”) | starsza pani (70 lat), zaniepokojona, podejrzliwa; adopcyjna matka Rebeki, żona Paula | Robin (nieodm.); Goodman (ż. nieodm.) |
| Benji Suco | m | pan / państwo (wzajemnie oficjalnie: „panie Suco”, „proszę pana”) | opiekuńczy, zamknięty w sobie, zrezygnowany; 47 lat, ojciec Zachory'ego, opiekun Alex, były partner Kai | Benjiego, Benjim; Suco (nieodm.) |
| Alex | ż | pani (wzajemnie na „pani” w całym bloku) | zamknięta, nieufna, opryskliwa; 25 lat, córka Kai, przyrodnia siostra Rebeki i Seana, mieszka z Benjim | Alex (nieodm.) |
| Zachory „Zach” | m | ty / bezpośredni, dziecięcy | energiczny, dziecięcy; 8 lat, syn Benjiego, przyrodni brat Rebeki i Seana | Zachory'ego / Zacha, o Zachu |
| Emilia | ż | ty / pan (policjantka na posterunku) | pomocna, życzliwa; koleżanka z policji w Thymevale | Emilii, Emilię, Emilio |
| Rebeka Goodman *(ofiara)* | ż | — | wspominana w śledztwie (32 lata, pierwsza ofiara) | Rebeki, Rebece, Rebekę, Rebeką; Goodman (ż. nieodm.) |
| Kaia *(wspominana)* | ż | — | biologiczna matka Rebeki, Seana i Alex | Kai, Kaię, Kaią (nie `Kaii`) |
| Elisa Cade *(wspominana)* | ż | — | żona Eliota Cade'a | Elisy, Elisie, Elisę, Elisą |
| Gracie Harton *(wspominana)* | ż | — | postać ze śledztwa | Gracie Harton (nieodm.) |
| Coop *(pies)* | m | — | pies (miska z napisem „Coop”) | Coopa, Coopem |
| Postacie minigry Police Boy | m / ż | ty (styl retro-parodii) | patetyczno-komiczny, retro RPG | Policyjny Chłopiec, Człowiek Sprawiedliwości, Zbrodek, Królstarszy, Damseline |

## Terminologia i nazwy powracające

| EN | PL | Uwagi |
|---|---|---|
| Merrylin Crater Camp | Obóz Krateru Merrylin | Oficjalna nazwa obozu |
| MCC | MCC | Skrótowiec nazwy obozu |
| camp | obóz | Nie używać formy „obozowisko” |
| resort | ośrodek | Rozróżniać od `camp` (obóz) |
| Thymevale | Thymevale | Miasteczko w pobliżu obozu; nieodm. |
| Thymevale Retirement Home | dom opieki w Thymevale | Zamiast „dom spokojnej starości” |
| Bombo | "Bombo" | Nazwa własna bomby wulkanicznej |
| Crime Station | Komisariat Zbrodni | Lokacja z minigry Police Boy |
| Mindcop | Mindcop | Nazwa własna głównego bohatera; odmienna w dialogach |
| Mindsurf | Mindsurf | Pisownia łączna, naturalna fleksja polska; bez formy „Mindsurfing” |
| Mindsurfed | Mindsurf ukończony | Status w notatkach postaci |
| Mindcloud | Chmura Umysłu | Element minigry Mindsurf |
| Mindbullet | Pocisk Umysłu | Element minigry Mindsurf |
| Ejection Counter | Licznik wyrzucenia | HUD minigry Mindsurf |
| Police Power | Policyjna Moc | Mechanika w minigrze Police Boy |
| Question / Questioned | Zapytaj / Przesłuchano | Przycisk interakcji / status w notatkach |
| Arrest / Arresting / Arrested | Aresztuj / Aresztowanie / Aresztowany(-a) | Dopasować rodzaj na kartach postaci |
| Search Warrant / Searched | Nakaz przeszukania / Przeszukano | Mechanika śledztwa |
| Notes / Quick Notes / Stuff / Topics | Notatki / Szybkie notatki / Rzeczy / Tematy | Zakładki interfejsu |
| Input Mode / Speech Mode / Colorblind Mode / Mindsurf Mode | Tryb sterowania / Tryb mowy / Tryb dla daltonistów / Tryb Mindsurf | Opcje w menu ustawień |
| FRENCH (slot menu) | POLSKI | Etykieta slotu polskiego w menu języków |
| backgammon | tryktrak | Zawsze w formie „grać w tryktraka” |
| craft beer | piwo kraftowe | — |
| volcanic bomb | bomba wulkaniczna | — |
| broken GPS tracker | zepsuty lokalizator GPS | Jednolicie w dialogach i UI |
| gym bag full of money | torba sportowa pełna pieniędzy | — |
| lantern | lampion | `latarnia` tylko dla `streetlights` |
| blackmail | szantaż | Nie mylić z `ransom` (okup) |
| knitted basket | pleciony kosz | — |
| Puppy | Psinka | Zdrobnienie w rozmowie z Paulem |
| Officer / police chief | funkcjonariusz / komendant | „funkcjonariusz” jako tytuł, „policjant” ogólnie |
