# Chained Echoes — Unity 2020.3.36f1 IL2CPP (Linux natywny) + BGDatabase + Dialogue System

- **Gra / build / platforma:** *Chained Echoes* (Deck13 / Matthias Linda, AppID `1229240`, Steam build `21147362`, Linux natywny x86_64 `Chained_Echoes.x86_64`).
- **Silnik i zasoby:** Unity `2020.3.36f1`, IL2CPP (`GameAssembly.so`, `global-metadata.dat`, brak `Managed/`), Addressables (`StreamingAssets/aa/catalog.json`, 637 bundli `StandaloneLinux64/*.bundle`).
- **Tekst (24 720 rekordów):**
  - `Chained_Echoes_Data/StreamingAssets/bansheegz_database.bytes` — binarna baza BansheeGz BGDatabase v7 (2 201 690 B, 25 tabel `tr_*`, 6 852 rekordów). Własny parser/eksporter i eksporter-importer (`tools/extract_en.py`, `work/handoff/import_export.py`) z odczytem zwrotnym.
  - 11 baz `DialogueDatabase` (Pixel Crushers Dialogue System, `MonoBehaviour` z `TypeTree`, 17 868 rekordów wraz z DLC *Ashes of Elrant*) w `packedassets_assets_all.bundle` (9 baz podstawowych) i `duplicateassetisolation6_assets_all_4a1bbd777aa93f48f34767d6afbe9f14.bundle` (2 bazy DLC).
- **Fonty i naprawa (offline ✔, runtime NIEPOTWIERDZONE):**
  - `LevelManager` wybiera slot 0 (`ChevyRay - Skullboy tmp` + `CE_tmp` w `gfx2_assets_all.bundle`); dodatkowo `CE` TMP i 3 osadzone TTF w `systemgfx_assets_all.bundle`, `LiberationSans SDF` w `packedassets`, `ChevyRay - Skullboy SDF` w `duplicateassetisolation6` oraz 3 legacy bitmapowe `UnityEngine.Font` (`ChevyRay - Skullboy`, `ChevyRay - Skullboy Mono`, `CE` z atrapą `ą == a`).
  - **Naprawa:** `FontPL` (`napraw --bez-blizniaka`, `tmp-wstaw`), a dla 3 fontów bitmapowych (`uv.height < 0`) wstawienie kafli z odwróconą osią Y (`tile[::-1]`) do `m_CharacterRects`. Przy `ChevyRay - Skullboy tmp Material` zachowano oryginalne `_TextureWidth/_Height = 512.0` dla spójności z współdzielonym materiałem.
- **Integracja i Addressables:**
  - `work/handoff/import_export.py` nakłada `dialogues.json` na już spatchowane fontowo bundle z `work/fonts/patched/`, przelicza `m_BundleSize` w `catalog.json` oraz CRC32 bloków UnityFS dla `duplicateassetisolation6` (pozostałe bundle mają `m_Crc = 0`).
  - Weryfikacja offline (`import_export.py`): 6 852 pól BGDatabase + 15 314 ID (`packedassets`) + 2 554 ID (`duplicateassetisolation6`) odczytane zwrotnie; kontrola wszystkich obiektów (`141 122`) i tekstur (`1 186`) w 5 bundlach bez błędów.
- **Pakowanie i testy:**
  - Ze względu na natywny Linux IL2CPP (brak `Managed/`, ograniczenia BepInEx 6 IL2CPP) i podmianę 7 plików (`bansheegz_database.bytes`, `catalog.json`, 5 bundli `StandaloneLinux64`), zbudowano `package/dist/ChainedEchoes_PL_1.0.0-rc1.zip` (53 MB) z instalatorem kopiującym (`templates/copy-installer/`) oraz `ChainedEchoes_header_PL.jpeg` (`1024×1024`).
  - Test rozpakowanego ZIP na kopii gry (`Gra Żółć`): instalacja, ponowna instalacja, ostrzeżenie o innej wersji (`n` i `T`) oraz odinstalowanie bez `GameFiles/` przeszły pomyślnie.
  - **Ograniczenia:** działanie w uruchomionej grze (runtime) **NIEPOTWIERDZONE**; paczka obejmuje wyłącznie `StandaloneLinux64` (Windows/Proton/GOG/Epic niebudowane i nietestowane).
