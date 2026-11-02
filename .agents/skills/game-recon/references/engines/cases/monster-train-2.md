# Monster Train 2 — Unity 2022.3 / Mono, I2 Localization + Ink, TMP dynamiczny

Studio / seria: Shiny Shoe / Big Fan Games, seria Monster Train (część 2; część 1: `monster-train.md`).
Silnik: Unity 2022.3.62f2, Mono, Windows x64 (Steam 2742830, build 22787024), Linux przez Proton.
Tekst: I2.Loc (4 obiekty `LanguageSourceAsset` w `resources.assets`) + Ink; 5 etykiet IMGUI w DLL.
Fonty: TextMeshPro, atlasy dynamiczne. Glosariusz: `../../../../glossary/references/monster-train-2.md`.
Źródło: projekt `MonsterTrain2_PolishTranslation` (`docs/ENGINE-CASE.md`, `ANALIZA.md`, `PAKOWANIE.md`), 2026-10-16/17.

## Tekst i integracja
- 10918 main + 1611 Ink + 5 DLL = 12534 wpisów. Typetree I2 niepełny w UnityPy → własny
  `tools/i2_codec.py` (schemat z `Assembly-CSharp.dll`), bajtowy round-trip czterech obiektów.
- Osobny slot `Polish/pl`; English musi zostać — helper inicjalizacji Ink wymaga EN.
  Dwa helpery dla `pl` zwracają EN do logiki Ink (nie UI) — to nie błąd przekładu.
- Pięć etykiet IMGUI: osobna, zatwierdzona poprawka DLL tylko dla PL.
- Zachowuj tokeny `[…]`, style, `{…}` i gałęzie pluralizacji `[i2p_…]`; liczby polskie:
  2/3/4/22/24/102 → Few, 5/11/12/14/21/25/100/101/112 → Plural (szczegóły: `NARRACJA.md` projektu).

## Fonty
- I2 przełącza TMP przez materiał niezależnie od początkowego PPtr — sam TTF nie dowodzi użycia.
- Journal → Caveat tylko dla PL (osobny font, TMP, materiał, atlas).
- **RC1: crash przy starcie w `FontEngine.TryAddGlyphToTexture_Internal`.** RC2 przeniosła
  piksele 15 dynamicznych atlasów ze strumieni `.resS` do danych inline → użytkownik: „Działa!”.
  Przyczyna (strumieniowanie) to hipoteza, nie uniwersalny dowód.

## Budowa i wydanie
- `tools/build_test_payload.py` (tekst+fonty+DLL), potem obowiązkowo `tools/repair_dynamic_atlases.py`.
- 0.2.0-rc2 po review (146 poprawek). Start gry potwierdzony dla 0.1.0-rc2; pełna rozgrywka
  i Windows NIEPOTWIERDZONE. Paczka zawierała pełne zasoby (stary instalator kopiujący).
- Po instalacji `_Data` gry nie jest źródłem oryginałów — przebudowa z zachowanych kopii.

## Pułapki
- Komplet tabel nie obejmuje grafik, wideo i 6 bundle DLC.
- Domyślny tekst TMP nie dowodzi widoczności w runtime.
