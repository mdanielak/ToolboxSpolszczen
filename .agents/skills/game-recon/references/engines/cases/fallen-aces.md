# Fallen Aces — Unity 6000.3 / Mono, zewnętrzne TXT (AcesData) + DLL, TMP statyczne w data.unity3d (w toku)

Studio / seria: — (nieustalone w projekcie).
Silnik: Unity 6000.3.10f1, Mono (logika w `FallenAces.CSharp.dll`), Windows; zasoby w spakowanym `data.unity3d` (1,31 GB).
Tekst: pliki `AcesData/*.txt` (napisy, epizody, notatki, porady) + literały `ldstr` w DLL + TMP w scenach.
Fonty: 5 TMP SDF statycznych w `sharedassets0` wewnątrz `data.unity3d`. Glosariusz: `../../../../glossary/references/fallen-aces.md`.
Źródło: projekt `Fallen Aces_PolishTranslation` (`docs/ANALIZA.md`, `EKSTRAKCJA.md`, `FONT.md`, `POSTEP.md`), 2026-10-25.
Stan: próbka i wygląd fontów zaakceptowane; pełny przekład nierozpoczęty, runtime NIEPOTWIERDZONE.

## Tekst
- `AcesData`: 1215 plików `.txt`; wyeksportowano 2535 tekstów z 537 plików (1866 wypowiedzi, 306 pól
  `text`, 42 porady, 321 innych). Składnia napisów: `T czas "tekst"` oraz `{ T czas } "tekst"`.
- ID = ścieżka względna + pole + numer wystąpienia; SHA-256 oryginałów zapisane, import
  (`tools/import_acesdata.py`) sprawdza je i zapisuje **tylko zmienione kopie plików**.
- Cudzysłów w PL jest odrzucany (złamałby składnię). Zachować znaczniki TMP i kody klawiszy.
- DLL: statyczny odczyt PE + `ldstr` (`tools/dll_strings`) → 4975 kandydatów do kwalifikacji
  (komunikaty UI, np. „Health is already full!”); wymagany hook runtime (BepInEx Mono).
- TMP w scenach: 317 kandydatów. Bundle `AcesData/Bundles` — bez fontów, tekst niesprawdzony.

## Fonty — bezpośrednia poprawka TMP
- Renderer potwierdzony z prefabów: menu BrushScriptStd SDF, napisy JosefinSans SDF; Action Man SDF
  dynamiczny z osadzonym Font (TTF tylko ó/Ó → 16 glifów dopisane z komponentów kroju).
- Pięć TMP (Action Man, Broadway CG, BrushScriptStd, Josefin Sans, Liberation Sans) dostało po 18/18:
  nowe glify, piksele SDF, `usedGlyphRects`, kerning skopiowany z liter bazowych; atlasy powiększone
  (np. 512² → 1024×512). Wynik: pełna kopia `data_pl.unity3d` (1,3 GB) — tylko do prywatnego testu.
- Użytkownik odrzucił wariant z fallbackiem — chciał oryginalnego wyglądu.

## Plan
- Tekst AcesData przez kopie plików; UI/DLL przez plugin BepInEx (Mono); fonty — podmiana zasobu.
