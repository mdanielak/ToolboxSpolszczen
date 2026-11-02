# Ale Abbey — Unity / IL2CPP, BepInEx 6 + plugin, teksty TSV w GameTexts, TMP z uzupełnieniami atlasów

Studio / seria: Hyperstrange.
Silnik: Unity, IL2CPP (`GameAssembly.dll`), Windows x64; BepInEx 6 IL2CPP (CoreCLR `dotnet/`, Doorstop `winhttp.dll`).
Tekst: `GameTexts/*.txt` — rekordy rozdzielane `\r\n`, pola `\t`: ID, EN, IT, SC, DE, ES, FR, RU (2978 wpisów).
Fonty: TMP (bitmapowe i SDF) + pikselowe LanaPixel; uzupełnienia PL w runtime. Glosariusz: `../../../../glossary/references/ale-abbey.md`.
Źródło: projekt `AleAbbey_PolishTranslation` (`README.md`, `docs/FORMAT-TEKSTOW.md`, `docs/FONT-FIX.md`), 2026-09 … 10.
Stan: **wydanie 1.0 (plugin 2.2.2), działanie potwierdzone przez użytkownika w grze.**

## Tekst
- PL zastępuje kolumnę Italian (indeks 2) — gra nie ma slotu PL.
- **Celowo mieszane końce linii:** rekordy kończą się CRLF, a wewnątrz opisów są zwykłe LF.
  Normalizacja końców linii lub serializer CSV niszczą plik. W Git: `-text` w `.gitattributes`.
- Cudzysłowy nie są escapowaniem CSV (`<sprite name="Beer">` ma dosłowne `"`); importer zdejmuje najwyżej
  jedną zewnętrzną parę, eksporter nie zmienia niezmienionych pól.
- Korpus roboczy: JSON EN/PL, ID `Plik.txt:Klucz`; walidacja odrzuca duplikaty kluczy.

## Fonty — plugin (najważniejsze lekcje)
- Sześć TTF (IM FELL, Liberation Sans, Sui Generis, Xiaolai Mono SC, LanaPixel, VT323-PL) jako źródło
  glifów 18/18 + osiem profili `.plfa` (format `PLATLAS1`) z glifami PL dorysowanymi do oryginalnych
  atlasów bitmapowych krojów (Byzantus, VeniceClassic, Oldania…) — 192 glify, korpus litery z oryginału.
- Plugin tworzy osobny statyczny font TMP (Alpha8 + materiał), porównuje parametry z fontem gry,
  przy niezgodności spada na TTF i loguje przyczynę.
- **Krytyczne dla cyklu TMP:** po zmianie fallbacków wołaj pełne `ReadFontAssetDefinition()` (z blokadą
  reentrancji). **Nie wołaj samodzielnie `InitializeCharacterLookupDictionary()`** na fontach gry —
  regresja 2.2.0: wyjątki na „zimnych” fontach, utrata znaków sterujących, znikające napisy.
  Nie patchuj getterów czytanych we własnym postfixie, nie wymuszaj `ForceMeshUpdate` w callbackach.
- Materiał/shader musi pasować do faktycznego trybu (bitmapa vs SDF) — nazwa „SDF” nic nie przesądza.
- Wyjątki `SetArraySizes`, `InitializeCharacterLookupDictionary`, `TMP_SubMeshUI.UpdateMaterial`
  = problem cyklu TMP, nie kodowania PL.

## Wydanie
- ZIP z BepInEx + plugin + teksty + fonty; logo PL podmieniane tylko przy języku polskim.
- W katalogu gry zostały stare paczki i kopie (v1.1, pretest) — przy porządkach nie mylić z grą.
