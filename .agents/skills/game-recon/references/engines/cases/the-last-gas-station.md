# The Last Gas Station — Unity 6000.3.8f1 / IL2CPP, I2 Localization, TMP Dynamic SDF (2026-11-19)

Studio / seria: Alawar (samodzielna gra).  
Silnik: Unity **6000.3.8f1** (Unity 6), **IL2CPP**, Windows x64 (Steam AppID `3690030`, build `26756068`).  
Tekst: `I2Languages` (`MonoBehaviour`, PathID `75427` w `data.unity3d`, `3 338 224` B, `4 594` termy, `4 468` niepustych wpisów EN w kolumnie `3`, `4 425` wpisów RU pomocniczych w kolumnie `2`).  
Fonty: `Ermilov-bold` (CFF OTF, `0/18` PL w oryginale -> rozszerzony przez `FontPL v2` + `ł` z ręcznego konturu, podpięty pod `Ermilov-bold SDF` w trybie Dynamic), `PixeloidMono` (`18/18` PL w TTF, `PixeloidMono SDF` przełączony z Static na Dynamic), `TildaSans-Regular` (`18/18` PL, Dynamic).  
Glosariusz: `../../../../glossary/references/the-last-gas-station.md`  
Stan: **wydanie `1.0.0-rc3` (instalator kopiujący ZIP ~89 MB); poprzednia wersja `1.0.0-rc2` potwierdzona w grze przez użytkownika (10 min) ✔.**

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

## Pakowanie i testy
- Instalator kopiujący (`templates/copy-installer/`, bez BepInEx 6 IL2CPP) pakuje `data.unity3d`, `duplicateassetisolation...bundle` i `catalog.bin` z kontrolą wersji (`TheLastGasStation.exe`, `data.unity3d`).
- Przetestowano rozpakowany ZIP na kopii ze spacjami i polskimi znakami (`Gra Próbna`): instalacja, ponowna instalacja, odinstalowanie bez `GameFiles/` (SHA-256 `data.unity3d` zgodne z oryginałem) oraz reakcja na inną wersję gry (`n` → exit 2, `T` → exit 0). Test Windows (`PS1`) i uruchomienie gry: **NIEPOTWIERDZONE**.
