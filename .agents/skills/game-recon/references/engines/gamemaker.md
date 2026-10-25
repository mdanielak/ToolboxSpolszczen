# gamemaker

Rozpoznanie: data.win lub platformowy odpowiednik, options.ini, audiogroup*.dat. Najpierw szukaj zewnętrznych JSON/CSV. UndertaleModTool jest kandydatem dla wspieranego formatu; zgodność potwierdź na kopii. Strings zawierają również kod, ścieżki i ID. Eksportuj z identyfikatorem i importuj wyłącznie tekst dla gracza. Sprawdź zasoby fontów, zakresy glyphów, atlas i metryki. Nie zakładaj identycznego data.win między buildami.

## Tryb YYC — tekst może być w EXE, nie w data.win (case: Death's Gambit)

GameMaker ma dwa tryby: VM (bytecode w `data.win`) i **YYC (YoYo Compiler, natywny
kod w EXE)**. W YYC tekst dla gracza bywa **wkompilowany w sekcję `.data` pliku EXE**
jako null-terminated C-stringi, adresowane wskaźnikami uint32 (VA) z kodu `.text`
(instrukcje `C7 04 24 <addr>`), a `data.win/STRG` zawiera wtedy głównie kod GML,
nazwy zasobów i shadery. Rozpoznanie YYC: osadzony `FORM` w `.text` EXE, symbole
`gml_Script_*`, duży EXE (setki MB). Dla IT↔EN brak tablicy wariantów — języki to
osobne bloki offsetowe w `.data`; ustalaj je GRANICAMI OFFSETU, nie samą klasyfikacją
słownictwa (krótkie IT/FR/ES mylą się). Import: in-place gdy nie dłuższy; dłuższy →
nowa sekcja PE + aktualizacja wskaźników. Font łaciński bywa pełny (Coldstyle miał
komplet PL) — potwierdzaj dokładnym parserem glyph table (count@desc+44, tablica
@desc+48), bo heurystyka zaniża liczbę glifów. Pełny przypadek: `cases/deaths-gambit.md`.
