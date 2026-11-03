# Monster Sanctuary — Unity 2018.4 / Mono, własna baza LocaData w MonoBehaviour, fonty 2D Toolkit (tk2d), nakładka BepInEx 5 (.NET 4.7.2)

Studio / seria: Moi Rai Games / Team17.
Silnik: Unity 2018.4.30f1, Mono x64 (build Steam 2.2.2.1), Windows / Linux (Proton).
Tekst: MonoBehaviour `WorldData` (`sharedassets0.assets`, PathID 11374), `List<LocaDataEntry>` — 5497 unikalnych kluczy (w tym warianty `##Female`).
Fonty: bitmapowe 2D Toolkit (`tk2dFontData`), atlas `atlas0` (PathID 83 w `sharedassets0.assets`), dorysowane 18/18 znaków PL.
Glosariusz: `../../../../glossary/references/monster-sanctuary.md`.
Źródło: projekt `Monster Sanctuary_PolishTranslation`, wydanie RC3, 2026-11-03.
Stan: spolszczenie ukończone w 100% (5497/5497 kluczy, 3 rundy review, 90 poprawek), nakładka portable BepInEx 5, gra ✔.

## Tekst i runtime injection
- Gra ładuje teksty do słownika przez `WorldData.BuildLocaDictionary()`, a odpytuje przez `Utils.LocalizeString(input, key, asianFont, forceMale)` / `Utils.LOCA`.
- Brak natywnego slotu językowego PL (enum `ELanguage` zawiera tylko EN, FR, ES, RU, IT, DE, CN, JP, PT).
- Zamiast modyfikować pliki `.assets`, zastosowano wtyczkę BepInEx 5 (`MonsterSanctuaryPL.dll`) z Harmony:
  - Postfix na `WorldData.BuildLocaDictionary`: po zbudowaniu słownika gry zastępuje wartości polskimi wpisami z zewnętrznego pliku JSON `strings.json` w `BepInEx/plugins/MonsterSanctuaryPL/`.
  - Prefix na `Utils.LocalizeString`: dynamicznie podmienia warianty płciowe (`##Female`) w zależności od płci wybranej przez gracza w `PlayerController.Instance.CharacterGender`.
- Składnia formatowania w grze: `{0}`, `{1%}`, `{championsDefeated}`, `{Keyword}` (słowa kluczowe wyróżniane kolorem) oraz `\n`. Oryginał zawierał literówkę deweloperów `{0%]` w jednym wpisie (zachowaną w oficjalnych lokalizacjach).

## Fonty i atlas 2D Toolkit (tk2d)
- Gra używa 2D Toolkit (`tk2dTextMesh` / `tk2dFontData`) z atlasem bitmapowym `atlas0` (512x512, PathID 83 w `sharedassets0.assets`).
- W atlasie zidentyfikowano pusty, przezroczysty pas o wysokości 30 pikseli (`y = 10..40`), w którym wrysowano 18/18 polskich glifów pixel-art, dopasowanych stylem i wysokością x-height do glifów bazowych:
  - Znaki diakrytyczne powstały z precyzyjnie dorysowanych akcentów pikselowych (ogonki, kreski, kropki, przekreślenia).
  - W `tk2dFontData` wstrzyknięto nowe definicje `tk2dFontChar` z obliczonymi współrzędnymi UV (`flipped = 0`).
  - **Pułapka geometrii tk2d:** Oryginalne glify z `flipped = 1` w 2D Toolkit używają transpozycji `TRANSVERSE` (`Image.Transpose.TRANSVERSE`), a nie zwykłego obrotu 90°. Nowe znaki PL najbezpieczniej dodawać bez obrotu (`flipped = 0`).
  - **Tuning metryk:**
    * Małe `ł`: `p0.x = -1.0`, `adv = 4.0` (zapobiega nachodzeniu poprzedzającej litery).
    * Wielkie `Ł`: usunięto czarny piksel przerywający pionowy słupek, `adv = 7.0`.
    * Litera `W`: poszerzono prawy margines advance z 9.0 do 10.0 px.

## Kluczowe pułapki i rozwiązania (Lessons Learned)
1. **Target runtime w Unity 2018.4 Mono — brak `netstandard.dll`:**
   - Wtyczka skompilowana domyślnie pod `netstandard2.0` kończy się cichym błędem Unity: `The script 'MonsterSanctuaryPL.Plugin' could not be instantiated!` i gra pozostaje w języku angielskim.
   - Silnik Unity 2018.4.30f1 Mono ładuje `mscorlib 4.0.0.0` i `System 4.0.0.0`.
   - **Rozwiązanie:** Skompilowanie projektu pod `.NET Framework 4.7.2` (`<TargetFramework>net472</TargetFramework>`) z użyciem pakietu NuGet `Microsoft.NETFramework.ReferenceAssemblies.net472`.
2. **Kwantyfikatory w polszczyźnie dla potworów czempionów:**
   - Dialogi i zadania często tłumaczyły „many Champion Monsters” formą męskoosobową (*„wielu / tylu... ilu / ilu potworów”*). W polszczyźnie potwory należą do kategorii męskozwierzęcej (*„wiele / tyle... ile / ile potworów czempionów”*).
3. **Ujednolicenie nazw krain między mapą a zadaniami:**
   - Sprawdzić zgodność banneru lokacji na mapie z dziennikiem zadań (np. *Horizon Beach* -> *Plaża Horyzontu*, *Ancient Woods* -> *Prastary Las*, *Snowy Peaks* -> *Ośnieżone Szczyty*).
