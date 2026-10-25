# Bug Fables: The Everlasting Sapling — 2026-10-24

- Build Steam 16477720, AppID 1082710, version.txt 1.2; Windows x64 przez Proton,
  nie natywny Linux. Unity 2018.4.12f1 / Mono: UnityFS data.unity3d + Managed DLL.
- Tekst: 2433 TextAsset w bundle; ResourceManager wyznacza ścieżki języków.
  Same nazwy obiektów powtarzają się; mapowanie opiera się na pliku/pathID/ścieżce.
  Polski zastępuje Español (languageid=1), nie wymaga zmiany wszystkich języków.
- Eksport/import zachowuje natywne TXT, fizyczne indeksy, pola @, |komendy| i parametry.
  Bieżący zakres walidacji: 6775 wierszy, 264 dokładne rendery; osobno literały DLL.
  BoardGame/Credits były poza pierwszym eksportem. TestRoom nie ma mapowania
  dialogues0 i pozostaje developerskim wyjątkiem; nie mapować go po samej nazwie.
- ES różni się strukturą od EN: Items ma końcowy RESERVED tylko w EN; dwie lokacje
  mają dodatkowy ES minibubble. Import wymaga jawnych wyjątków, nie zip() z obcięciem.
- Zapis z zabezpieczonych oryginałów na kopii; świeży odczyt wynikowego bundle
  porównuje wszystkie 126456 obiektów, dopuszczając tylko oczekiwane zmiany.
  RC3: 264 TextAsset + 2 Font + Texture2D + Sprite = 268 zmian; DLL osobno.
- UnityPy bez wygenerowanego typetree nie czytał części MonoBehaviour (tylko 32 B).
  Projektowy TypeTreeGeneratorAPI i poprawki schematów pozwoliły odczytać 4020/4020;
  155 niepustych stringów stanowiło nazwy techniczne, nie dalsze dialogi. Nie zapisywać
  niepełnego drzewa; sam udany odczyt kilku pól nie dowodzi poprawnego schematu.
- Fonty to legacy dynamiczne Font, nie TMP/BMFont. Puste CharacterRects są cache,
  nie dowodem braku PL. Sprawdzać osadzone źródło i niepuste kontury, nie sam cmap.
  Uzura miała cmap 18/18 PL, ale wszystkie te kontury puste; ó/Ó w D3 też były puste.
- Dialogi slotu 1 używają BubblegumSans (Font 8431); Meadow PL dodaje 14 konturów CFF,
  zachowuje 235 dawnych glifów/metryk, 18/18 PL; pochodna na SIL OFL, nazwa zmieniona.
  Ranga drużyny używa fontu 2 → FontID=1 → D3Streetism (8430), nie Meadow.
  Street PL v2 dopisuje/wypełnia 18 liter; mocniejsze belki ł/Ł z zachowaniem advance.
- Użytkownik zaakceptował próbki Meadow/logo i Street v2. Screeny starszej instalacji
  wykazały obcy glif w Randze i kolizje łamania; NIE potwierdzają nowej poprawki.
- Layout: OrganizeLines (RID 1360) zawija wg GetLetterOffset/CharacterInfo.advance.
  Ręczne |line| ze składni EN dodawały piąte linie w PL. Usunięto kontekstowo 906/1640,
  pozostawiono 734 (menu/listy/akapity/szyldy/efekty), skrócono 12 wierszy.
  Nie zmieniono next, indeksów, parsera ani globalnej wielkości fontu.
- Walidator dopuszcza wskazane sekwencje line per klucz, nadal chroni inne komendy;
  wynik odtwarzalny z baseline. EnemyTattle: nazwa @ bestiariusz @ Vi @ Kabbu @ Leif.
  Szacunek hmtx/kwantyzacji 1/25 nie zastępuje Unity; 6 ryzyk to zmienne/statystyki
  i warunkowe unpauseline. Nie usuwać wszystkich *line ani stosować limitu dymka do UI.
- RC3 PRYWATNE: dwie delty BFPLD001/gzip COPY+ADD; SH/BAT oraz helpery Go x64.
  Linux i Wine/BAT z końcowego ZIP przeszły testy cyklu, błędów, backupów i cofnięcia
  na sztucznych drzewach. Wine nie dowodzi natywnego Windows/Deck ani Unity.
- Na polecenie zainstalowano RC3, hashami potwierdzono wyniki i poprzedni stan w
  .bugfables-pl-state/first/. Wznowienie: sprawdzić realne hashe przed reinstalacją.
  Gry nie uruchamiano; runtime/fonty/layout RC3 NIEPOTWIERDZONE, testuje użytkownik.
- RC3 tylko do osobistego testu, bez udostępniania: README D3Streetism zabrania
  redystrybucji bez zgody; akceptacja próbki i format delta nie nadają takich praw.
  Grafiki walki/awansu odłożone; scenografia jako późniejszy dodatek, zakres niepełny.
- Narzędzia: Python 3.12.3, UnityPy 1.25.4, fontTools 4.66.1; toolbox Pillow 12.3.0,
  projektowy audyt TypeTreeGeneratorAPI 0.0.10/Pillow 13.0.0; Cecil 0.11.6, .NET 8.0.426,
  Go 1.27.1, Wine 9.0. Środowisk nie mieszać. Dowody lokalne: docs/LAYOUT.md,
  FONT.md, INTEGRACJA.md, PAKOWANIE.md, POSTEP.md oraz tools/import_spanish.py,
  layout_fix.py, layout_rules.py, check_dialogue_layout.py i package/test_delta.py.
