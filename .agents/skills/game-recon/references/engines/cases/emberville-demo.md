# Emberville Demo

Unity 6 (`6000.1.17f1`) / Mono (`MonoBleedingEdge`, `mono-2.0-bdwgc.dll`), Windows x64 Steam build (AppID: 2295170).

## 1. Miejsca tekstu i Unity Localization (Addressables)
- Cały tekst gracza (1799 wpisów w 41 tabelach `StringTable`) znajduje się w bundle Addressables:
  `Emberville_Data/StreamingAssets/aa/StandaloneWindows64/localization-string-tables-english(en)_assets_all.bundle`.
- Odpowiadające czytelne klucze tekstowe przechowywane są w:
  `Emberville_Data/StreamingAssets/aa/StandaloneWindows64/localization-assets-shared_assets_all.bundle` (MonoBehaviour `SharedTableData`).
- Kod gry w `Assembly-CSharp.dll` zawiera wyłącznie logi silnika (`Debug.Log`) i procedury proceduralnego generowania; brak ukrytych tekstów fabularnych w IL.

## 2. Eksport / Import
- Autorski konwerter oparty na `UnityPy 1.25.3` deserializuje tabele `m_TableData` z zachowaniem unikalnych ID, typetree MonoBehaviour i metadanych.
- Zapis przez `obj.save_typetree(tree)` i `env.file.save()` odtwarza binarny bundle zgodny z Unity Addressables.
- Tagi wejścia Unity Input System (`<Move>`, `<PrimaryAttack>`, `<Interaction>`, `<ToggleInventory>`, `<Submit>` itp.) są w grze traktowane jako pojedyncze samonapędzające się symbole wejściowe i wymagają dodania do `VOID_TAGS` w adapterze walidatora, aby nie były traktowane jako niesparowane tagi HTML.

## 3. Fonty i akcenty
- Główny font dialogów i interfejsu to TextMeshPro `Emberfont` w `defaultlocalgroup_assets_all_f43a43eec9c8c15dfec7d24e8a6564e0.bundle`.
- Tryb: Dynamic (`m_AtlasPopulationMode: 1`). Wewnętrzny font TTF to `emberfont-intermediate` (FontStruct 2024, moduł 10x10, unitsPerEm 2048).
- Wersja oryginalna posiadała tylko `ó` i `Ó`.
- **Pułapka wizualna:** Akcent ostry nad małymi literami (w tym fabrycznym `ó`) złożony z 1 modułu wygląda jak kropka (`ż`). Wymagał zamiany na 2-blokowy ukośny schodek (`acute_lower`), spójny z akcentami wersalików i metrykami FontStruct.
- Po uzupełnieniu 16 brakujących glifów do TTF i wstrzyknięciu do bundle, TextMeshPro dynamicznie generuje prawidłowe polskie znaki w runtime.

## 4. Pakowanie
- Standardowy copy-installer (`build.py` z automatycznym wykrywaniem katalogu gry w bibliotece Steam, tworzeniem backupu `.bak`, weryfikacją SHA-256 oraz instalatorem Windows PowerShell i Linux Bash).
- **Uwaga Windows dla build.py copy-installera:** w `zipfile` odczyty ścieżek `z.read(...)` wymagają normalizacji separatorów `p.relative_to(...).as_posix()`, inaczej `str(p)` na Windows rzuca `KeyError` ze względu na ukośniki odwrotne.

## 5. Addressables 2.7.0 i weryfikacja CRC (czarny ekran)
- Sama podmiana bundli w `StreamingAssets/aa/StandaloneWindows64/` wywołuje w Unity Addressables błąd:
  `CRC Mismatch. Provided ... calculated ... from data. Will not load AssetBundle`
  co skutkuje brakiem załadowania tabel/fontów, wyjątkiem `NullReferenceException` w `OptionsPanel.SyncSetup()` / `MainMenuManager.Start()` i czarnym ekranem na starcie gry.
- `Emberville_Data/StreamingAssets/aa/catalog.bin` zawiera strukturę `AssetBundleRequestOptions` dla każdego bundla z polami `m_Crc` (uint32) oraz `m_BundleSize` (uint32).
- Wyzerowanie pola `m_Crc` (`0x00000000`) w `catalog.bin` wyłącza weryfikację CRC dla danego bundla w `AssetBundleProvider` Unity.
- **Krytyczna pułapka wersji:** `catalog.bin` musi być spatchowaną kopią z AKTUALNEGO buildu gry, a nie przeniesionym plikiem z innej wersji/paczki! Starszy `catalog.bin` odwołuje się do starych bundli monoskryptów (np. `..._monoscripts_fe9b74ba...`), co wywołuje błąd `RemoteProviderException: Invalid path in AssetBundleProvider` i czarny ekran po logo Unity.
- Dołączenie spatchowanego bieżącego `catalog.bin` do listy plików instalatora (`files` w `config.json`) całkowicie eliminuje problem i pozwala na bezbłędny start gry (potwierdzone w `Player.log`: 0 błędów, załadowano komplet 62 593 obiektów).
