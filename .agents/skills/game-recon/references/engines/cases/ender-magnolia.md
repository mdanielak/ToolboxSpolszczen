# ENDER MAGNOLIA: Bloom in the Mist — Unreal Engine 5 (Pak v11 + IoStore, Locres v3, CFF CID-keyed)

Przypadek: [ENDER MAGNOLIA: Bloom in the Mist, Steam Windows x64 / Proton, AppID 2725260, wersja 2026-11-19].
Projekt w `EnderMagnolia_PolishTranslation/`.

## 1. Silnik i archiwa
- **Silnik:** Unreal Engine 5 (`EnderMagnoliaSteam-Win64-Shipping.exe`, moduł `Zion`, Windows x64).
- **Archiwa:** Hybrydowe — nieszyfrowany `EnderMagnolia-Windows.pak` (Pak v11, `Fnv64BugFix`, `MountPoint: ../../../`, Oodle, 4459 plików) + kontenery IoStore `EnderMagnolia-Windows.utoc/.ucas` oraz `global.utoc/.ucas`.
- **Narzędzia:** `repak` 0.2.3 (`repak get` / `repak pack --version V11 --mount-point ../../../`), własny `tools/locres_tool.py`.

## 2. Rurociąg tekstów (`en-US` Locres v3)
- Wszystkie teksty gracza (3744 wpisy) znajdują się w `.pak` w formacie `.locres` v3 Compact (z zachowaniem `SourceStringHash` i kodowaniem UTF-16LE dla znaków spoza ASCII):
  - `EnderMagnolia/Content/Localization/Game/en-US/Game.locres` (2053 wpisy w 54 przestrzeniach `DT_*` / `ST_*`),
  - `EnderMagnolia/Content/Localization/Event/en-US/Event.locres` (1691 wpisów w 339 przestrzeniach `EVT_*`),
  - `Debug/en-US/Debug.locres` (0 wpisów).
- W przeciwieństwie do *ENDER LILIES* nie ma osobnego katalogu `en/` dla `Game`/`Event` — wszystkie angielskie teksty są w `en-US`.
- **Tagi RichText:** `<noise>...</>` (zamykane przez `</>`). Brak placeholderów `printf` (`%s`/`%d`) — wyłącznie `{0}`..`{3}`; w `review_tools.py` warto usunąć `PRINTF` z `TOKENS`, by uniknąć fałszywych alarmów przy `%`.

## 3. Fonty (`FOT-PearlStd-L.ufont`, OpenType/CFF CID-keyed)
- **Runtime:** `UFont` `FNT_Zion.uasset` (`EFontCacheType::Runtime`, 139 referencji w `_Zion/`), `DefaultTypeface` wskazuje na `EnderMagnolia/Content/_Zion/UI/Fonts/FOT-PearlStd-L.ufont` (2.71 MB, 9355 glifów, `Adobe-Japan1-7`, `fontRevision=2.0`, `VORG=880`). Nie ma potrzeby modyfikować `FNT_Zion.uasset` w IoStore.
- **Poprawka (`tools/patch_fonts.py`, bez `OgonekFix`):**
  - Oryginał miał 4/18 znaków PL (`ł ó Ł Ó`), przy czym natywne `ó` miało przydługą kreskę wersalikową (`206×253`, `yMax=729`).
  - Dla małych `ć ń ó ś ź` wygenerowano spójną, krótszą kreskę CFF (`146×157`, `yMax=633..635`); dla `Ś Ź Ń Ó Ć` i `ż Ż` złożono z natywnych znaków kroju.
  - Dla `ą ę Ą Ę` zbudowano od zera klasyczne ogonki CFF (`build_classic_ogonek`, `skia-pathops` 0.9.2 + `fontTools` 4.66.1) z kontrolowaną grubością Light (`~54–57` → `~23–24`), `yMin=-200..-201` i oryginalnym `advanceWidth` (`588, 536, 732, 515`), zachowując `hhea=(880,-120,1000)` i `VORG` + rozszerzając `GPOS` `kern` (`3926 → 4010` par).

## 4. Pakowanie i status testów
- **Paczka:** `EnderMagnolia_PL_1.0.0-rc1.zip` (copy-installer, payload: `EnderMagnolia-Windows_P.pak`, 3.29 MB).
- **Testy:** `review_tools.py validate 20` (`wiersze=3744; puste_PL=0; PL==EN=173; błędy=0`), `locres_tool.py verify` (2/2 roundtrip OK), test instalatora na kopii gry (`test copy łódź`) OK. Test w uruchomionej grze: **NIEPOTWIERDZONE**.
