# Crypt Custodian — GameMaker YYC (x64), translations.ini, fonty Nerko w data.win przez UndertaleModTool

Studio / seria: Kyle Thompson / Top Hat Studios.
Silnik: GameMaker, Windows x64, LLVM/YYC (`options.ini`), Steam 2394650.
Tekst: `translations.ini` (sekcje językowe, numeryczne ID) — 1327 wpisów, PL w sekcji `[english]`.
Fonty: bitmapowe GameMaker (4 × Nerko) w `data.win`, przebudowane narzędziami UMT/CSX. Glosariusz: `../../../../glossary/references/crypt-custodian.md`.
Źródło: projekt `CrypyCustodian_PolishTranslation` (`README.md`, `DISCOVERY.md`, `RUNTIME_TEST_RESULTS.md`, `docs/DEVELOPMENT.md`), 2026-09-27 … 29.
Stan: **publiczna beta 1.0-beta, teksty potwierdzone przez użytkownika w grze.** Ten sam autor co Islets (`islets.md`).

## Który plik jest aktywny — test kanarka
- W katalogu gry są `translations.ini`, `translations2.ini` i `translations - Copy.ini` (rozbieżne).
- Test: w `[english]` ID `1` zmieniono `Hello?` → `CCINI1` (ta sama długość pliku, 6 bajtów), użytkownik
  uruchomił grę po angielsku i zobaczył `CCINI1` → aktywny jest `translations.ini`. Potem przywrócono kopię.
  **Tani, rozstrzygający test — stosuj zawsze, gdy w grze leży kilka kandydatów na plik tekstu.**
- Gracz wybiera język English; nowej sekcji językowej gra nie wykrywa (niepotwierdzone).
- Znaczniki `[wave]`, `[rainbow]`, `[shake]`, `[delay]`, kolory, dźwięki, postacie i `$` — chronione parserem.

## Fonty (Nerko × 4)
- Brak TTF w grze; fonty i atlasy w `data.win`. Glify PL dorysowane w atlasach (233/233 testów atlasu),
  writer `data.win` (UMT/CSX, .NET 10) z kontrolą no-op/snapshot i round-trip.
- Osobne poprawki optyczne małego `ł` i kreski `ł/Ł` (warianty porównane na podglądach) oraz advance —
  pojedyncza litera potrafi wymagać kilku iteracji; trzymaj bramki regresji pikseli innych znaków.
- Pełny `data.win` w paczce (154 MB ZIP) — instalator sprawdza wersję gry; Verify integrity / aktualizacja
  usuwa patch.

## Pułapki
- Rozbudowany, wielowarstwowy pipeline (przypięte wejścia, no-clobber, osobne procesy) — skuteczny, ale
  kosztowny; przy kolejnych grach GameMaker zacznij od prostszej ścieżki z `islets.md` / `deaths-gambit.md`.
