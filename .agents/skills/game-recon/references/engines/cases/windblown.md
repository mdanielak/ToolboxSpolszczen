# Windblown — Unity 6000.3f1 / IL2CPP, Unity Localization + Addressables 2.9.1, FontPL v2 (2026-11-21)

Studio / seria: Motion Twin (samodzielna gra).  
Silnik: Unity **6000.3f1** (Unity 6), **IL2CPP**, Windows x64 / Proton (Steam AppID `1911610`).  
Tekst: **Unity Localization** (`19` tabel `StringTable *_en`, `7 198` wpisów, `64` puste) w bundlu Addressables `0481485bfe25b93ca9ae06f53c853b2f.bundle` (wszystkie `MonoBehaviour` w bundlach mają pełne `TypeTree`; w `resources.assets` / `sharedassets*.assets` brak `TypeTree`). Klucze w `SharedTableData` (`46c941530c6f45cd51b8e149487c8160.bundle`).  
Fonty: `LTMuseum-{Reg,RegItalic,Bold,BoldItalic} SDF` (Static, `2/18` PL, brak `m_SourceFontFile` — zrekonstruowane TTF + `FontPL v2` `Hybrid SDF`, `18/18` PL + dziedziczony kerning), `SofiaSansSemiCondensed-* SDF` (`6` wariantów Dynamic, `18/18` PL), `LiberationSans SDF` (`18/18` PL).  
Glosariusz: `../../../../glossary/references/windblown.md`  
Stan: **wydanie `1.0.0-rc1` (instalator kopiujący ZIP, przetestowany na kopii gry ✔); rendering w uruchomionej grze NIEPOTWIERDZONY.**

## Tekst i integracja (Addressables 2.9.1)
- `UnityPy 1.25.4` (`read_typetree` / `save_typetree` + `env.file.save(packer="lz4")`) poprawnie modyfikuje `0481485bfe25b93ca9ae06f53c853b2f.bundle` (`0` wyzerowanych obiektów, `7 198 / 7 198` wpisów zgodnych 1:1 przy ponownym odczycie).
- `global-metadata.dat` (wersja 39, `22 075` literałów) nie zawiera dialogów ani opisów UI; `Dialogue` w `4fe83ce5...bundle` to wyłącznie referencje `LocalizedString`. `terms_en` (`b824a9f7...bundle`) to EULA Motion Twin (pozostawione w EN).
- W `catalog.bin` (Addressables `2.9.1`) dla wszystkich zmodyfikowanych bundli (`0481485b...`, `2ca66cda...`, `292a1f4d...`) zaktualizowano `m_BundleSize` i wyzerowano `m_Crc = 0`.

## Fonty (`FontPL v2` + pułapki TMP SDF)
- **Pułapka `SofiaSansSemiCondensed-* SDF`:** Mimo `m_AtlasPopulationMode = 1` (Dynamic) i podpiętego TTF `18/18` PL wszystkie 6 tekstur `512×512` miało `m_IsReadable = False`, `m_StreamData` do `.resS` oraz `m_IsMultiAtlasTexturesEnabled = 0`. Dopieczono 16 glifów PL w górny pas, przełączono tekstury na inline `Alpha8` (`m_IsReadable = True`, `stream = ""`) i ustawiono `MultiAtlas = 1`.
- **Pułapka krzyżowych `_MainTex` w `LTMuseum`:** Materiały `LTMuseum-RegItalic SDF-Glow` i `LTMuseum-RegItalic SDF-Glow-Hover` wskazują `_MainTex` na atlas `LTMuseum-Reg SDF Atlas`. Wiązanie materiałów wyłącznie po `_MainTex PathID` (nie po nazwie) gwarantuje poprawne `_TextureHeight`.
- **Porównanie `FontPL v2` vs `font-check`:** Użytkownik wybrał `FontPL v2` (płynniejsze ogonki `ąęĄĘ`, spójniejsza waga kropki `Ż` w `Bold` i lepsze prowadzenie kursywy w porównaniu side-by-side).

## Pakowanie i testy
- Instalator kopiujący (`templates/copy-installer/`, `Windblown_PL_1.0.0-rc1.zip`, 4 pliki + markery `Windblown.exe`, `catalog.bin`).
- Testy offline na kopii gry (`Gra Próbna Windblown`): pierwsza instalacja, ponowna instalacja, odinstalowanie bez `GameFiles` (SHA-256 `catalog.bin` zgodne z oryginałem), test innej wersji (`n` → exit `2`, `T` → exit `0`). Test Windows (`PS1`) oraz uruchomienie samej gry: **NIEPOTWIERDZONE**.
