# ENDER LILIES: Quietus of the Knights — Unreal Engine 4.26 (Pak v11 + IoStore, Locres v3, CFF CID-keyed)

Przypadek: [ENDER LILIES: Quietus of the Knights, Steam Linux native, AppID 1369630, wersja 2026-11-19 (`1.0.0-rc3`)].
Projekt w `EnderLilies_PolishTranslation/`.

## 1. Silnik i archiwa
- **Silnik:** Unreal Engine 4.26 (`EnderLiliesSteam-Linux-Shipping`, Linux x64).
- **Archiwa:** Hybrydowe — nieszyfrowany `EnderLilies-LinuxNoEditor.pak` (Pak v11, `MountPoint: ../../../`, 3671 plików) + kontener IoStore `EnderLilies-LinuxNoEditor.utoc/.ucas` (13 713 zasobów, Zlib).
- **Narzędzia:** `repak` 0.2.3 (`repak get` / `repak pack --version V11 --mount-point ../../../`), własny `tools/locres_tool.py`.

## 2. Rurociąg tekstów (`en` + `en-US` Locres v3)
- Wszystkie teksty gracza (1720 wpisów) znajdują się w `.pak` w formacie `.locres` v3 Compact (z zachowaniem `SourceStringHash`, kodowanie UTF-16LE dla znaków spoza ASCII):
  - `StringTables/en-US/StringTables.locres` (1288 wpisów nadpisanych właściwym angielskim),
  - `StringTables/en/StringTables.locres` (1629 wpisów bazowych, w tym 283 realne teksty UI nieobecne w `en-US`: `ST_Common`, `ST_AchievementMenu/TITLE`, `ST_BossRush`, `ST_Challenge`, podstawowe `ST_Aptitudes` oraz 58 nieużywanych placeholderów dev),
  - `Subtitles/en-US/Subtitles.locres` (149 napisów przerywników; w `Subtitles/en/` były tylko ID kluczy).
- **Pułapka `en` vs `en-US`:** Sama podmiana `en-US` zostawiłaby po angielsku klucze dziedziczone z `en` (`ST_Common/BACK`, `FOOTER_*`, `ST_BossRush`). Kompilujemy oba warianty (`en-US` i `en`) zarówno dla `StringTables`, jak i `Subtitles`.
- **Tagi RichText:** `<ending.subtitle_alt>...</>` (zamykane przez `</>` zamiast `</ending.subtitle_alt>`).

## 3. Fonty (`FOT-PearlStd-L.ufont`, OpenType/CFF CID-keyed)
- **Runtime:** `CompositeFont` `FOT-PearlStd-L_Font.uasset` (`EFontCacheType::Runtime`, 71 widgetów UI + `DT_RichTextStyle_Default`/`Subtitle`). Trzy `SubTypefaces` (`russian`, `korean`, `chinese-traditional`) mają puste `Cultures` i obejmują wyłącznie bloki Unicode cyrylicy/Hangul/CJK. Cały zakres łaciński (`U+0000–U+017F`) renderuje `DefaultTypeface` → `FOT-PearlStd-L.ufont`.
- **Braki i poprawka:** Oryginalny `FOT-PearlStd-L.ufont` (surowy SFNT `OTTO`, CID-keyed, 9354 glify + `VORG`) miał 4/18 znaków PL (`ł ó Ł Ó`). `OgonekFix` (`skia-pathops` 0.9.2 + `fontTools`) złożył 10 glifów z akcentów `ó`/`Ó` i kropki (`ć ń ś ź ż Ć Ń Ś Ź Ż`, wysokość akcentów minuskuł wyrównana do `ó` `yMax = 635`), a `tools/patch_fonts.py` dodał kaligraficzne ogonki CFF (`ą ę Ą Ę`, jednolita głębokość `yMin = -200/-201`) z zachowaniem oryginalnego `advanceWidth` (`ą=588`, `ę=536`, `Ą=732`, `Ę=515`).
- **Czego nie robić:** Eksport fontu przez FontForge konwertuje go z `CID-keyed` na `name-keyed` (traci `VORG` i 20 glifów), a niekontrolowane przesunięcia lub poszerzanie `advanceWidth` psują rytm kroju (ostatecznie w `1.0.0-rc3` przywrócono oryginalne `advanceWidth` z ujednoliconą głębokością ogonków).

## 4. Pakowanie i status testów
- **Paczka:** `EnderLilies_PL_1.0.0-rc3.zip` (~2.1 MB, copy-installer, payload: `EnderLilies-LinuxNoEditor_P.pak`, `3 190 148 B`, zaktualizowany `FOT-PearlStd-L.ufont` `2 723 028 B` + `ENDERLILIES_header_PL.jpeg` 1024×1024).
- **Testy:** `review_tools.py validate 20` (`wiersze=1720; puste_PL=0; PL==EN=33; błędy=0`), `locres_tool.py verify` (4/4 roundtrip OK), `inspect_font` (`missing: []`, 18/18 PL, `CID-keyed` + `VORG`), wygląd próbki fontu zatwierdzony przez użytkownika, test instalatora na kopii gry (`test copy łódź`, z `1.0.0-rc1`) OK; paczka zainstalowana w `EnderLilies/Content/Paks/`. Test w uruchomionej grze: **NIEPOTWIERDZONE**.
