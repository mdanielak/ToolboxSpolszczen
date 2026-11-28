# The Last Gas Station — Unity 6000.3.8f1 / IL2CPP, I2 Localization, TMP Dynamic SDF (2026-11-19)

Studio / seria: Alawar (samodzielna gra).  
Silnik: Unity **6000.3.8f1** (Unity 6), **IL2CPP**, Windows x64 (Steam AppID `3690030`, build `26756068` → `26808175` → aktualizacja `26915455`).  
Tekst: `I2Languages` (`MonoBehaviour`, w `data.unity3d`, `4 603` termy, `4 477` niepustych wpisów EN w kolumnie `3`, pomocnicze RU w kolumnie `2`).  
Fonty: `Ermilov-bold` (CFF OTF, `0/18` PL w oryginale -> rozszerzony przez `FontPL v2` + `ł` z ręcznego konturu, podpięty pod `Ermilov-bold SDF` w trybie Dynamic), `PixeloidMono` (`18/18` PL w TTF, `PixeloidMono SDF` przełączony z Static na Dynamic), `TildaSans-Regular` (`18/18` PL, Dynamic).  
Glosariusz: `../../../../glossary/references/the-last-gas-station.md`  
Stan: **wydanie `1.0.0-rc6` (`26915455`), plus `1.0.0-bepinex-il2cpp` (`33` MB, z instalatorami BAT/PS1/SH) i `1.0.0-dynamic-patcher` (`142` KB, potwierdzony na buildzie `26915455`); poprzednia wersja `1.0.0-rc2` potwierdzona w grze przez użytkownika (10 min) ✔.**

## Tekst i integracja (`Unity 6 IL2CPP`)
- `I2Languages` nie ma zapisanego `typetree` (`read_typetree()` rzuca `ValueError`), ale `UnityPy.file.save(packer="lz4")` na `data.unity3d` działa poprawnie — w tym buildzie w oryginale 3 managery (`DelayedCallManager`, `RuntimeInitializeOnLoadManager`, `StreamingManager`) mają `byte_size == 0`, poza nimi `new_zeroed == 0` na `134 265` obiektów.
- Bezstratny kodek binarny (`tools/i2_tool.py`) parsuje i odtwarza `I2Languages` co do bajta (`3 338 224` B round-trip); PL zastępuje kolumnę `English` (indeks `3`).
- `global-metadata.dat` (`11 463` literałów) nie wykazał hardcoded stringów UI; pozostałe `TextAsset` i `MonoBehaviour` to słowniki TMP oraz odwołania GUID/I2.
- Dwa wpisy powitalne (`UI/PlaytestWelcomeText03*`) używają zwykłego tekstu w nawiasach kwadratowych (`[demo version]`, `[this is not the final version]`) — walidator `review_tools.py` wymagał zawężenia regexu `TOKENS` i wykluczenia spacji w `PRINTF` (`100% artificial`).

## Fonty i Addressables
- `MainFont` deleguje do `Ermilov-bold SDF` (Static, `0/18` PL, brak `m_SourceFontFile`) i `Play-Bold SDF` (`16/18`, brak `ĆŃ`). `CompFont` deleguje do `PixeloidMono SDF` (Static, `16/18`, brak `Ąą`, ma podpięty `Font: PixeloidMono` `18/18`).
- Zduplikowane zasoby fontów występują też w bundlu Addressables `duplicateassetisolation_assets_all_fec9f51cea1e5ca484f7df57a410dd65.bundle`.
- Rozwiązanie (`tools/integrate.py`): podmiana `Ermilov-bold` na `Ermilov-bold-FINAL.otf` (`23 992` B), ustawienie `m_AtlasPopulationMode = 1` (Dynamic) na `Ermilov-bold SDF` (offset `260`) i `PixeloidMono SDF` (offset `272`) oraz podpięcie `m_SourceFontFile` (offset `776`) w `data.unity3d` i bundlu Addressables; aktualizacja `m_BundleSize` (`88832`) i wyzerowanie `m_Crc` (`88828`) w `catalog.bin` (Addressables `2.9.1`).
- Podgląd Pillow i ponowny odczyt `UnityPy`/`TTFont` potwierdzone offline; render SDF w runtime Unity pozostaje **NIEPOTWIERDZONY**.

## Pakowanie i testy (3 warianty odporności na aktualizacje)
- **Instalator kopiujący (`1.0.0-rc6` dla `26915455`):** `templates/copy-installer/`, pakuje `data.unity3d`, `duplicateassetisolation_assets_all_59c497f9ab03cc21710cf6ed0b0a5607.bundle` i `catalog.bin` z kontrolą wersji (`TheLastGasStation.exe`, `data.unity3d`). Kolejne aktualizacje Steam (`26756068` → `26808175` → `26915455`) zmieniały `PathID` oraz nazwę bundla Addressables, przez co stara paczka nie pasuje do nowego buildu.
- **Wersja 1 — BepInEx 6 IL2CPP (`1.0.0-bepinex-il2cpp.zip`, `33` MB):** plugin C# (`net6.0`, `HarmonyLib.AccessTools`, `0` błędów) wstrzykujący w runtime `strings_pl.json` (`4 477` wpisów) do `I2.Loc.LanguageSourceData.mTerms`, blokujący `Google_WebServiceURL` oraz podpinający `Ermilov-bold-FINAL.otf` do `TMP_FontAsset`. Przebudowany przez `templates/bepinex-portable/build.py` + `copy-installer` na pełną paczkę z instalatorami BAT/PS1/SH (`--slug the-last-gas-station-bepinex`); przetestowany cykl na kopii z innym modem BepInEx (`instaluj.sh` → ponowna instalacja → `odinstaluj.sh` bez `GameFiles`); **uruchomienie nakładki BepInEx w grze: NIEPOTWIERDZONE**.
- **Wersja 2 — Dynamiczny Patcher UnityFS `delta == 0` (`1.0.0-dynamic-patcher.zip`, `142` KB):** samowystarczalny parser `UnityFS v8` + `LZ4` w czystym Pythonie (`dynamic_patcher.py`) i czystym C# dla PowerShell `Add-Type` (`DynamicPatcher.cs`). Potwierdzona pełna kompatybilność po realnej aktualizacji Steam `26808175` → `26915455` bez zmian w kodzie patchera (`30/7754` bloków `data.unity3d`, `2/1894` bloków bundla `59c497f9...`, aktualizacja `catalog.bin` offset `88832`, cykl instalacja/reinstalacja/odinstalowanie SHA-256 ✔); test `PS1` na Windows: **NIEPOTWIERDZONY**.
