---
name: fontpl-v2
description: Polskie litery w foncie gry narzędziem FontPL (nowy generator, w kroju projektanta) — tylko na wyraźne polecenie użytkownika; domyślną ścieżką fontów pozostaje font-check.
---

# fontpl-v2

Uruchamiaj **wyłącznie na polecenie użytkownika** (`$fontpl-v2`, „użyj FontPL”). Nie zastępuje
`font-check`: ten nadal decyduje, który zasób renderuje tekst i jak go podmienić w grze. FontPL
robi tylko warstwę glifów — dorabia brakujące `ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ` w pliku fontu (TTF/OTF/TTC/
WOFF, TrueType i CFF) i renderuje je do atlasów.

## Środowisko

Kod: `<toolbox>/FontPL` (ścieżka toolboxa z `.agents/TOOLBOXSPOLSZCZEN.txt` lub
`.codex/TOOLBOXSPOLSZCZEN.txt`). Wymaga `fonttools`, `skia-pathops`, `Pillow`, `numpy`
(`FontPL/requirements.txt`). Wspólne `.venv` toolboxa nie ma `skia-pathops` ani `numpy` — nie
doinstalowuj ich bez zgody; zaproponuj osobne `FontPL/.venv`:

```sh
python3 -m venv "<toolbox>/FontPL/.venv"
"<toolbox>/FontPL/.venv/bin/python" -m pip install -r "<toolbox>/FontPL/requirements.txt"
```

Wywołanie po pełnej ścieżce, bez zmiany CWD i bez `PYTHONPATH` (Windows: `.venv\Scripts\python.exe`):
`"<toolbox>/FontPL/.venv/bin/python" "<toolbox>/FontPL/run_fontpl.py" <polecenie> ...` — poniżej
skrótowo `fontpl <polecenie>`.

## Kroki

1. **Diagnoza** — na kopii fontu wyjętego z gry:
   `fontpl sprawdz work/fonts/` → OK / CZĘŚCIOWO / NIE dla każdego kroju. Wykrywa też atrapy
   (`ą` zmapowane na `a`, pusty glif, `.notdef`). Wynik do `docs/FONT.md`.
2. **Naprawa** — `fontpl napraw work/fonts/Font.ttf -o work/fonts/pl --podglad`.
   Raport mówi przy każdej literze, skąd jest znak: `font` (z tego fontu, np. kreska z `é`,
   kropka znad `i`), `bliźniak` (ten sam krój z pełną wersją w systemie / `--blizniaki DIR`),
   `rysowany` (model dopasowany do 98 krojów). Szerokości liter = szerokości liter bazowych
   (`ł` też — projektanci rzadko poszerzają komórkę; kreska może wystawać w lewo, tak jak
   u nich), kerning dziedziczony, bit strony kodowej 1250 ustawiony. `--znaki ąę` ogranicza
   zakres, `--przebuduj` składa od nowa także litery, które font ma (np. brzydkie).
   Kroje kursywowe/oblique są rozpoznawane po pochyleniu konturów — znaki rysowane są
   pochylane razem z literą.
3. **Akceptacja wyglądu** — pokaż użytkownikowi PNG z `--podglad` (lub `fontpl podglad
   NOWY --przed STARY -o podglad.png`) i zbierz jednorazową akceptację jak w `font-check`.
4. **Atlasy** (TMP statyczny, BMFont, bitmapy) — `fontpl glify Font_PL.ttf --rozmiar 64 --sdf 8
   -o work/atlas/` daje PNG każdej litery (SDF w konwencji TMP: 0,5 na krawędzi, `--sdf` =
   Padding) i `glyphs.json` z metrykami (advance, bearing, rozmiar). Bez `--sdf` — zwykła maska.
   Rozmiar i Padding weź z istniejącego atlasu gry. Znak, którego font nie ma, jest pomijany
   (nie trafia do atlasu jako `.notdef`), a lista pominiętych znaków ląduje w `glyphs.json`
   i w stdout — sprawdź ją, bo brak w atlasu to cicha dziura w napisach.
5. **Integracja w grze** — jak w `font-check` i lekcjach silnika (PPtr konkretnej etykiety,
   fallbacki, ponowny odczyt zapisanego zasobu). FontPL nie zapisuje bundli, paków ani atlasów.

## Granice

Fonty zmienne (`fvar`/CFF2) trzeba najpierw zinstancjonować. Font z 65 535 glifami nie przyjmie
nowych — wtedy zostań przy `font-check`. Nowe glify nie mają hintingu (tabele `hdmx`/`LTSH`
są usuwane). Ostrzeżenie „poniżej descendera” znaczy, że silnik może przyciąć ogonek. Podgląd
offline nie potwierdza renderu w grze.
