# Islets — GameMaker (VM, x86), wielojęzyczny INI, font bitmapowy w data.win

Studio / seria: Kyle Thompson / Armor Games Studios.
Silnik: GameMaker Studio 2, VM (nie YYC), `data.win` 136 MB, Windows x86 (WOW64), Steam 1669420.
Tekst: `translation_islets.ini` (sekcje `[english]`…`[chinese]`, ~1000 ID na język).
Fonty: bitmapowe GameMaker (FONT + TXTR w `data.win`, atlas QOI/bz2). Glosariusz: `../../../../glossary/references/islets.md`.
Źródło: projekt `Islets_PolishTranslation` (`docs/ANALIZA.md`, `METODA.md`, `FONT.md`, `PAKOWANIE.md`, `DEBUG_CRASH.md`), 2026-10-29 … 11-02.
Stan: tekst + review ukończone (927 wierszy), RC5 zainstalowana; render PL w grze NIEPOTWIERDZONY. Prace prowadzone w Oh My Pi.

## Tekst — który plik jest aktywny
- W katalogu gry leży kilka INI: `translation_islets_english.ini` (eksport jednej sekcji),
  `translation_islets - Copy*.ini` (stare kopie dewelopera) i właściwy wielojęzyczny `translation_islets.ini`.
- **RC2 nie działała, bo podmieniała pliki eksportowe**, a gra czyta wielojęzyczny INI.
  RC3+: PL nakładane po ID do sekcji `[english]` aktywnego pliku; inne sekcje bez zmian.
- Format `ID = tekst` (bez cudzysłowów, przecinki i średniki w treści). Tagi `[shake]`, `[wave]`,
  `[break]`, `[delay,166]`, `[*ff406f]`, `[$c5aea1]`, `[background,…]` przenoszone 1:1.
  `999999` = metadane, `9999999999` = zwykły tekst.
- Pliki `.yy/.png` fontów w katalogu gry to artefakty dewelopera — silnik ich nie czyta.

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
