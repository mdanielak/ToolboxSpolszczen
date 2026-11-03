# Islets — GameMaker (VM, x86), wielojęzyczny INI, font bitmapowy w data.win

Studio / seria: Kyle Thompson / Armor Games Studios.
Silnik: GameMaker Studio 2, VM (nie YYC), `data.win` 136 MB, Windows x86 (WOW64), Steam 1669420.
Tekst: `translation_islets.ini` (sekcje `[english]`…`[chinese]`, ~1000 ID na język).
Fonty: bitmapowe GameMaker (FONT + TXTR w `data.win`, atlas QOI/bz2). Glosariusz: `../../../../glossary/references/islets.md`.
Źródło: projekt `Islets_PolishTranslation` (`docs/ANALIZA.md`, `METODA.md`, `FONT.md`, `PAKOWANIE.md`, `DEBUG_CRASH.md`), 2026-10-29 … 11-02.
Stan (2026-11-03): RC13 zainstalowana w Steam; 1022 wiersze PL po 7 rundach review. Render w grze POTWIERDZONY przez uruchomienie kopii:
menu główne, opcje grafiki i dźwięku (polskie znaki OK). NIEPOTWIERDZONE: intro, dialogi, 95 nowych wpisów, szerokość nazw zdolności w banerze.
Prace: Oh My Pi, potem Claude Code. Ten przypadek zawiera sprostowanie błędnych założeń z RC2–RC5 (patrz niżej).

## Tekst — który plik jest aktywny
- W katalogu gry leży kilka INI: `translation_islets_english.ini` (eksport jednej sekcji),
  `translation_islets - Copy*.ini` (stare kopie dewelopera) i właściwy wielojęzyczny `translation_islets.ini`.
- **RC2 nie działała, bo podmieniała pliki eksportowe**, a gra czyta wielojęzyczny INI.
  RC3+: PL nakładane po ID do sekcji `[english]` aktywnego pliku; inne sekcje bez zmian.
- Format `ID = tekst` (bez cudzysłowów, przecinki i średniki w treści). Tagi `[shake]`, `[wave]`,
  `[break]`, `[delay,166]`, `[*ff406f]`, `[$c5aea1]`, `[background,…]` przenoszone 1:1.
  `999999` = metadane, `9999999999` = zwykły tekst.
- ~~Pliki `.yy/.png` fontów to artefakty dewelopera~~ — **BŁĄD, sprostowane w RC6**: patrz „Scribble i .yy” niżej.

## Fonty (Font1, TitleFont — Averia Sans Libre Bold)
- Oryginał: 205 glifów, z PL tylko Ł ł Ń ń Ó ó; brak 12 znaków. Font_intro (Averia Serif Light) tylko Latin-1.
- Rekord FONT: nagłówek 48 B (size f32 −28, zakres, TPAG), `glyphCount` + tablica wskaźników,
  glif 16 B (`char, srcX, srcY, srcW, srcH, shift, offset, pad`). Wolny pas atlasu y=416..511.
- Glify PL składane z baz Averia + akcentów (pomocniczy mini-TTF tylko do rasteryzacji, nie w paczce).
- **Nieudana próba (RC2/RC3): nowy chunk `PLF1` na końcu `data.win` + przekierowanie FONT[9] i TXTR[22]**
  → crash przy starcie (access violation przy zwalnianiu tablicy obiektów), mimo spójnej struktury statycznie.
- **RC4/RC5: przebudowa rekordu Font1 i TitleFont in-place + podmiana `TXTR[22]` (4096², bz2/QOI)**,
  bez dodatkowych chunków. RC4 bez crasha, ale TitleFont bez PL na zrzutach → RC5 łata też TitleFont.

## Pakowanie
- Instalator nakłada rekordy fontów, TXTR i patch INI na `data.win` gry (sprawdza hash celu, backup,
  odinstalowanie) — paczka 3,6 MB zamiast pełnego `data.win`.
- Test A/B na kopiach (oryginał/PL INI × oryginalny/PLF1 `data.win`) wskazał przyczynę crasha.

## Scribble i pliki .yy — kluczowa lekcja (RC5 → RC6)
- Gra rysuje tekst przez **Scribble 6.0.13c** (widać w logu: „Scribble: Welcome to Scribble…”). Scribble bierze listę glifów
  (x, y, w, h, shift, offset, zakresy) z `<Font>.yy` leżących **obok Islets.exe** (Font1, TitleFont, Font_intro, Font_number…),
  a piksele z atlasu fontu w `data.win` (TXTR). Rekord FONT w `data.win` nie wystarcza.
- Objaw RC4/RC5: glify dodane tylko do FONT+TXTR → w grze `?` (Scribble: SCRIBBLE_MISSING_CHARACTER). Litery obecne w oryginale (ł, ń)
  działały, wszystkie dodane dawały `?` — to szybka diagnoza „lista glifów z .yy”.
- Naprawa: dopisać glify do `glyphs` i `ranges` w `.yy` (CRLF oryginału zachować; wstawiane wiersze też CRLF), z tymi samymi
  metrykami co w atlasie. Instalator podmienia teraz 5 plików (data.win, INI, TitleFont.yy, Font1.yy, Font_intro.yy) z backupem/rollbackiem.
- Test: kopia gry (hardlinki dużych plików) + osobny `LOCALAPPDATA` + uruchomienie i zrzut ekranu; menu `Rozpocznij grę/Wyjście/Opcje dźwięku` poprawne.

## Źródło tekstu: porównaj eksport z żywym INI (RC11)
- Praca szła na `translation_islets_english.ini` (eksport) — **nieaktualny**: żywy wielojęzyczny INI (v1.0.0.3) miał **95 dodatkowych ID**
  (`Press Any Button`, `Hold … to skip`, `LANGUAGE`, speedrun, opcje wyzwań, opisy trudności, klawisze) i 18 zmienionych tekstów.
  Patcher INI zmienia tylko ID obecne w PL, więc brakujące zostają po angielsku. Zawsze porównaj zbiór ID i treść sekcji `[english]` żywego pliku z eksportem.
- Kierunki/klawisze (UP/DOWN/SPACE…) i przyciski pada (START, RT…) zostawiaj lub tłumacz zgodnie z napisami na urządzeniach.

## Glify składane i pułapki rasteryzacji
- Font_intro (Averia Serif Libre Light 24 pt = **32 px**; rozmiar skalibrowany na istniejących glifach — wymiary i `shift` = round(advance)):
  pobrany TTF z Google Fonts (OFL) ma ó Ó ł Ł, ale **Ń/ń są zmniejszone i podniesione** → składaj z N/n + akcent; reszta z baza + ´/˙/˛.
  Akcent ostry nad wersalikami podnieś o ~6 px (jak w Ó). Rekord FONT Font_intro zostawiono bez zmian (Scribble czyta .yy); atlas w wolnych wierszach.
- Ogonki ą ę Ą Ę w Font1/TitleFont wisiały oderwane (łączył je tylko blady obrys): osadzaj ogonek na dolnej prawej stopie **czystej litery**
  z atlasu z zachodzeniem i kontrolą spójności obiektu (alpha ≥ 110 → jedna składowa). Zmiana szerokości = `w` w rekordzie FONT i `.yy`.
- Nowy chunk (`PLF1`) → crash; rekord in-place wymaga zmieścić się w pierwotnym rozpiętości (Font1/TitleFont bez kerningu, 217 glifów).
  TXTR[22] przebudowuj przyrostowo (kodowanie QOI od pierwszego zmienionego piksela) i weryfikuj dekodowaniem.

## Nazwy własne i pakowanie (RC6–RC13)
- Nazwy opisowe tłumaczone znaczeniowo i odmieniane (potwory, miejsca, zdolności), imiona zostają; listy nazw wysp w dopełniaczu.
  Nazwy zdolności dłuższe od oryginału → sprawdzić baner odblokowania w grze (NIEPOTWIERDZONE).
- Etykiety UI w oryginale są WIELKIMI literami — ujednolicono (z pominięciem tagów `[...]`).
- Test instalatora bez uruchamiania gry: kopia z hardlinkami → install → sumy z manifestem → uninstall → sumy oryginałów.
  Przy uruchamianiu gry z automatu (SendKeys) okno może nie mieć fokusu — nie zakładaj, że klawisze trafiły do gry.
