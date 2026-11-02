# Monster Sanctuary — Unity 2018.4 / Mono, własna baza LocaData w MonoBehaviour, fonty 2D Toolkit (w toku)

Studio / seria: Moi Rai Games / Team17.
Silnik: Unity 2018.4.30f1, Mono x64 (build Steam 2.2.2.1), Linux przez Proton.
Tekst: MonoBehaviour `WorldData` (`sharedassets0.assets`, PathID 11374), `List<LocaDataEntry>` — 5484 wpisy.
Fonty: bitmapowe 2D Toolkit (`tk2dFontData`), nie TMP. Glosariusz: `../../../../glossary/references/monster-sanctuary.md`.
Źródło: projekt `Monster Sanctuary_PolishTranslation` (`docs/ANALIZA.md`, `EKSTRAKCJA.md`, `README.md`), 2026-11-02.
Stan: rekonesans i ekstrakcja gotowe; przekład, fonty i plugin w toku — runtime NIEPOTWIERDZONE.

## Tekst
- Cała lokalizacja przechodzi przez `Utils.LocalizeString(input, key, asianFont, forceMale)` / `Utils.LOCA`;
  język = enum `ELanguage` (EN, FR, ES, RU, IT, DE, CN, JP, PT) — brak slotu PL.
- `LocaDataEntry`: 19 stringów (Key, String, 8 języków, 9 wariantów żeńskich) + `MaxChars` (limit UI);
  tablica od bajtu 109348 do końca obiektu; stringi = uint32 długość + UTF-8 + wyrównanie do 4.
- 12 wpisów ma `StringFemale` → eksport z sufiksem `##Female` (5496 pozycji).
- Statyczny przegląd `Assembly-CSharp.dll` (ilspycmd 11.2): brak tekstów fabularnych poza bazą;
  `Credits` (TextAsset) osobno, `FilterList` (filtr wulgaryzmów) nie tłumaczyć.

## Fonty
- `NormalFont` / `SmallFont` (`tk2dFontData`, 1280 znaków, mapowanie `chars[kod Unicode]`);
  pozycje PL istnieją, ale mają zerowe metryki i brak UV → trzeba dorysować glify w atlasie
  i uzupełnić `tk2dFontChar`. Języki azjatyckie przełączają się na inny font.

## Plan integracji (zalecany)
- Portable BepInEx 5.4.x (Mono x64) + plugin C#: wstrzyknięcie PL do `WorldData.LocaData`/
  `LocaDictionary` przy inicjalizacji, podmiana atlasu i `chars` tk2d w runtime, PL w `OptionsMenu`.
  Bez zmian w `.assets`. Proton: `WINEDLLOVERRIDES="winhttp=n,b" %command%`.
