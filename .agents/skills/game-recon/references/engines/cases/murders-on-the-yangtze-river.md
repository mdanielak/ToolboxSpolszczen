# Murders on the Yangtze River (山河旅探) — Unity 2019.4 IL2CPP + HybridCLR + YooAsset 2.0.0

- **Gra / build / platforma:** *Murders on the Yangtze River* (*山河旅探*), studio OMESCAPE; Steam AppID `1746030`, `buildid` `17331736`, Windows x64 (test instalatora na kopii Linux/Proton).
- **Silnik:** Unity **2019.4.36f1c1**, **IL2CPP** (`GameAssembly.dll` + `global-metadata.dat`), **HybridCLR** (`HotFix_Project.dll` w bundlu YooAsset) oraz **YooAsset 2.0.0** (`PackageManifest_*_1.5.9.bytes` + `.hash`).
- **Tekst i ekstrakcja:**
  - `shanhelvtan_Data/StreamingAssets/yoo/ConfigData/configdata_assets__多语言配置_en_*.bundle` (24 użyteczne bundle JSON: `dialogDic`, `Case_Character`/`Case_MyStery`/`Case_Proof`, 19 423 wpisy; `en_图片多语言.bundle` to tylko GUID-y; w `casemodel` obiekt `999999999` to niezlokalizowany test CN).
  - `shanhelvtan_Data/StreamingAssets/localization.json` (11 kluczy pre-init UI).
  - `HotFix_Project.dll` (`#US` heap): wyłącznie stringi techniczne/logi (skan statyczny).
  - Ekstrakcja i import: `tools/extract_import.py` (`UnityPy 1.25.4`), zachowanie `\r\n` w JSON.
- **Pułapka YooAsset 2.0.0:**
  - Pole `FileCRC` w `PackageManifest_*_1.5.9.bytes` ma kolejność bajtów **little-endian** (`struct.pack('<I', zlib.crc32(b) & 0xffffffff).hex()`), a nie big-endian `:08x`. Po aktualizacji MD5, CRC32 i `FileSize` (i64) należy zaktualizować plik `.hash` (MD5 z `.bytes`).
- **Fonty (`font-deprecated` + `FontPL` API):**
  - Wersja EN używa statycznych atlasów TMP SDF (`En_TypeOneFont`, `En_TypeTwoFont`, `En_TypeFiveFont`, `En_TypeSixFont`), `Cn_TypeThreeFont` (2132 znaki), `ADOBEKAITISTD-REGULAR SDFBeforeInit`, `SIMHEI SDFBeforeInit` oraz dynamicznego `simkai Announcement SDF ` (`simkai.ttf`).
  - **Pułapka dawców akutu:** w chińskich atlasach znaki `é` (`En_TypeOneFont`) i `` ` `` (`ADOBEKAITISTD`) mają nietypowy/przecinkowaty kształt — lepiej wygenerować klasyczną ukośną kreskę (~53°), a dla `En_TypeTwoFont` zachować `bx=1.0`, `adv=8.0/15.0` (jak `l/L`) z marginesem 5 px. W `SIMHEI SDFBeforeInit` wyrównać `m_HorizontalBearingY` w skali `25/34` (`_q64`).
  - Ponowny odczyt w `UnityPy 1.25.4`: `0` wyzerowanych obiektów we wszystkich 8 bundlach fontowych i 24 bundlach `ConfigData`.
- **Pakowanie i testy:**
  - Copy-installer (`1.0.0-rc1`, 37 plików, 16 MB ZIP) zamiast BepInEx 6 (ze względu na HybridCLR + czyste rozdzielenie zasobów EN w YooAsset).
  - Cykl `instaluj.sh` / `odinstaluj.sh` na kopii gry ze spacjami i polskimi znakami przeszedł w 100% (`SHA-256` przywróconych oryginałów zgodny).
  - **Ograniczenie:** brak uruchomienia gry na żywo — działanie w runtime Unity pozostaje **NIEPOTWIERDZONE**.
