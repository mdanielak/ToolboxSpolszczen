# Ion Fury — EDuke32 (Build) / natywny Linux, CON + DEF `localization`, fonty kafelkowe ART (`tilefont`)

Studio / seria: Voidpoint / 3D Realms / seria Bombshell. Silnik: EDuke32 (Build), `fury.bin` natywny Linux x64 (Steam).
Tekst: skrypty CON (`definequote`, `redefinequote`, `qputs`, `definelevelname`, `definevolumename`,
`defineskillname`, `dcd` — opisy kodów) + `fury.def` bloki `localization` + `menu.def` (`name "…"`).
Fonty: kafle ART w `tiles000.art` mapowane przez `tilefont <baza> { chr "X" tile }` w `content.def`.
Glosariusz: `../../../../glossary/references/ion-fury.md`.
Źródło: projekt `IonFury_PolishTranslation` (docs/REVIEW.md, FONT.md, PAKOWANIE.md), 2026-11-15; przejęte rc4 od innego autora.
Stan: 1.0.0-rc10; teksty po 2 rundach review; glify dużego fontu zaakceptowane przez użytkownika na podglądzie
offline i wgrane do gry instalatorem; **runtime (wygląd w grze) NIEPOTWIERDZONE** testem agenta.

## Tekst
- Dane gry w `fury.grp` = zwykły ZIP. **Luźne pliki w katalogu gry nadpisują grp** — paczka = luźne
  `scripts/*.con`, `fury.def`, `menu.def`, `content.def`, `autoexec.cfg`, bez dotykania grp.
- `autoexec.cfg` z `locale pl` wybiera blok `localization "pl"`; blok `"default"` trzymaj identyczny
  (kopia) — narzędzie review aktualizowało tylko `pl` i rozjechało bloki; po każdym apply synchronizuj.
- `definegamefuncname` = **klucze `fury.cfg`** (`MouseButton0 = "Fire"`). Tłumaczenie psuje bindowania.
  Zostaw EN, a polskie etykiety menu daj w `localization` jako `string "Turn Left" "Obrót w lewo"`.
- Kodowanie: EN latin-1, PL UTF-8, końce CRLF; czytaj/pisz bajtami (read_text psuje round-trip CRLF).
- Kody formatu: `^NN` kolor, `%ld`/`%s`. Quote bywa doklejany do innego (`qputs`+`qstrcat`) —
  sprawdzaj interpunkcję na styku (brakujący przecinek w złożonym komunikacie terminala).
- Adapter review (review_tools.py): regex na komendy CON + `string "EN" "PL"`; klucz `plik:linia`
  lub `fury.def:<EN>`; round-trip bajtowo identyczny. 1296 wierszy, 0 pustych.

## Fonty (Build ART)
- ART: `BUILDART` + version/num/start/end, potem sizex[], sizey[], picanm[], piksele kolumnami;
  255 = przezroczysty; yoffset w picanm bity 16–23 (signed). Paleta: `basepalette_000.raw`.
- 2822 STARTALPHANUM ma pełne PL; 2940 BIGALPHANUM (tylko wielkie) miał tylko Ó; 3072 MINIFONT Óó.
- Nowe glify: wolne kafle (3241+, 3374+, sprawdzone w ART i CON/DEF) przez
  `tilefromtexture N { file "polski/fonts/N.png" yoffset Y }` + `chr` w istniejącym `tilefont`.
- Centrowanie Build: top = y − (h/2 + yoffset); akcent nad literą → yoff = +Δ/2, element pod → −Δ/2.
- rc4 (cudze) mapowało Ą→A itd. osobnym `tilefont` w fury.def = utrata znaków; usunięte.
- Kreski Ć/Ń/Ś/Ź z Á (3187), kropka Ż z Ё (3207) — przeszczep z fontu gry wygląda natywnie.
- **Ą/Ę/Ł rysowane ręcznie — 4 iteracje z użytkownikiem:**
  1. maska z automatycznym cieniowaniem: cienki kanciasty „L” jako ogonek, cienki ukośnik Ł — odrzucone;
  2. ogonek = zaokrąglony haczyk w grubości kreski fontu (ASCII-art z kolorami: jasna lewa krawędź
     0xca, wypełnienie 0xc2–0xc0, cień 0xbc/0xbb, obrys 0xad/0xa8), wtapia się w nogę — przyjęte;
  3. belka Ł na trzonie → „nie na literze”; belka tylko po bokach z cieniem trzonu → „wygląda jak za literą”;
  4. przyjęte: belka przylega do trzonu (w jej wierszach cień/obrys trzonu zastąpiony belką),
     segmenty poziome jak ramiona E, lewy 2 px niżej, prawy 2 px wyżej (skos schodkowy). Ł szersze o 3 px.
- Lekcja: pokazuj warianty w powiększeniu ×8–12 obok bazowej litery i ramion E/K; użytkownik ocenia
  „przylega / za literą / na literze” — styl fontu (ramiona odcięte, kreska 6 px + 2 px cienia) decyduje.
- Brak glifu „–” (półpauza) w fontach: tekst z „–” wyświetla dziury — wykrywaj skanem znaków vs `chr`.

## Pakowanie
- Szablon copy-installer (toolbox): markery `fury.grp` + `fury.grpinfo` (rc4 miał `fury.exe` → nie
  wykrywał natywnego Linuksa), version_check SHA-256 obu. 39 plików, ZIP ~217 KB.
- Testy (Linux, kopia gry w ścieżce ze spacją i „ąę”): instalacja, reinstalacja, inna wersja [T/n],
  odinstalowanie; potem instalacja w prawdziwym katalogu gry. Windows .ps1 NIEPOTWIERDZONE (brak PowerShell).
- Nie przeglądano tekstur z napisami (ART) ani osiągnięć Steam (poza plikami gry).

## Aktualizacja 2026-11-16 (rc11) — test w grze przez użytkownika
- Zrzuty 1920x1080 (okno wyjścia, ekran historii): polskie litery STARTALPHANUM i małego fontu wyświetlają się (potwierdzenie
  użytkownika zrzutami); **za długie wiersze** — tekst w ramkach nie jest zawijany: wiersz za ramką albo ucięty.
- Pomiar offline: szerokość = Σ(szerokość kafla + 1) z ART; ekran 640x480 ≈ 0,47 × suma przy `hudx_scale` 32768
  (kalibracja 3 napisami, zgodność ±1%); skala 1080p = 2,25, offset szerokoekranowy (1920−640·2,25)/2 = 240.
- Limity: dialog radiowy (x=89, scale 41472, ramka 5525 192 px ×1,6875 od x≈1) ≤ 383 = EN max; okno wyjścia ≤ ~436;
  historia ≤ ~1221. Najlepszy limit praktyczny: maks. szerokość EN danej ramki. Skrypt: `tools/fonts/textwidth.py`.
- Pułapka: puste zapasowe `redefinequote 20x` w dialogach kuszą do zawinięcia na dodatkowy wiersz, ale zmieniają
  linię nietekstową (adapter/walidator odrzuca) — przeredaguj w tych samych wierszach.
- Lekcja procesu: kontrolę szerokości w pikselach (z limitem ramki) rób przed pierwszym RC, nie po zrzutach — samo
  porównanie długości PL/EN w znakach daje długą listę bez progu i nie mówi, który wiersz faktycznie wyjdzie za ramkę.
- Teksty silnika w menu (np. „Episode:”, „Health:”, „No obsolete saves found!”) przechodzą przez `localization` — dodawaj
  brakujące na podstawie `strings fury.bin` wokół już przetłumaczonych. Komunikaty z `\n"%s"` mają klucz z prawdziwą
  nową linią; parser DEF (scriptfile) zna tylko escape `\"`, nie zamienia `\n`, enter w cudzysłowie dzieli token,
  `//` w cudzysłowie zaczyna komentarz (źródło: mirror EDuke32 na GitHub). Warianty z `\n` dodane w rc12 — NIEPOTWIERDZONE.

## Aktualizacja 2026-11-30 — wcześniejsza ścieżka Windows (rc1)

Źródło: pierwotna wersja tego przypadku (rc1, 2026-11-08), zachowana tylko w kopiach toolboxa w grach
i odzyskana z backupów; nie powtórzona w rc4–rc12. Warunki inne niż powyżej (Windows x64, nie natywny Linux).
- Integracja przez katalog nakładek EDuke32 `autoload/fury.grp/`: pliki stamtąd są montowane z wyższym
  priorytetem niż zasoby bazowego `fury.grp`, bez modyfikacji oryginałów; instalator kopiujący tworzył tę
  nakładkę i pozwalał na czyste odinstalowanie. Bieżąca metoda (luźne pliki w katalogu gry) jest prostsza;
  `autoload/` to alternatywa, gdy luźne pliki kolidują z innymi modami.
- Wpis rc1 podawał „gra i instalator przetestowane ✔” na Windows; obecny stan rc10+ na Linuksie pozostaje
  runtime NIEPOTWIERDZONE — to dwa różne buildy i platformy, nie przenoś potwierdzenia między nimi.
