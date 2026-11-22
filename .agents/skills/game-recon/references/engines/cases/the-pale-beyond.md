# The Pale Beyond — Unity 2021.3.45f2 / Mono, Ink JSON, BepInEx 5

Build: Steam AppID `1266030`, Unity `2021.3.45f2`, Mono x64 (`The Pale Beyond.exe`, `Managed/` bez agresywnego strippingu — `mscorlib.dll` 4,63 MB). Projekt `The Pale Beyond_PolishTranslation`, wydanie `1.0.0-rc3` (ocena `ocen-spolszczenie-smart`: **9.0/10** — Jakość 9.5, Wierność 9.5, Klimat 9.5, Technikalia 7). Runtime w grze **NIEPOTWIERDZONE** (testy offline i kompilacja ✔).

## Tekst i eksport/import
- **Główna fabuła:** `TextAsset` `ThePaleBeyondAlphaScript` (10 041 202 B, `inkVersion: 21`, UTF-8 BOM) w `sharedassets0.assets`, ładowany przez `CoffeeBox.Ink.InkMaster` → `new Ink.Runtime.Story(string)`.
- **Ekstrakcja Ink (`tools/ink_tool.py`):** deterministyczne przejście drzewa `root` rozróżniające:
  - zwykłe stringi `^...` poza `# ... /#` i `ev ... /ev`,
  - teksty wyborów w `ev str ^... /str /ev` przed `{'*': ...}`,
  - knoty `~ret` zwracające tekst gracza (z wykluczeniem technicznych `T1_HasMainStoryContent`, `*TutorialCount` oraz węzłów `DEBUG_*`).
  - Eksport: **38 263** wpisy (`translation/en/ink.json`); `verify-roundtrip` potwierdził 100% zgodność bajtową z kanonicznym JSON oryginału.
  - **Pułapki Ink:** prefiks `Player:` na początku linii (4171 wystąpień) jest technicznym znacznikiem mówcy; sufiksy `£...`, `@...`, `^...` i tagi `<resource_...>`, `<axis_...>`, `<button_...>` muszą pozostać nienaruszone.
- **UI i `#US` DLL (`tools/ui_extract.py`):** 151 wpisów z `level0`, `level1` oraz `#US` `Assembly-CSharp.dll` (parser PE/.NET w czystym Pythonie, bez `dnfile`). 48 `Achievements` i 43 `CharacterData` w Addressables pozostały poza głównym słownikiem.

## Fonty
- `DOMINICA.ttf` (`resources.assets`): miał tylko **4/18 PL** (`łóŁÓ`), główny krój dialogów i wyborów. Naprawiony wariant **FontPL v2** (`work/DOMINICA-PL.ttf`) uzupełniony o `…`, `°` i podzieloną tabelę `kern` (`[9000, 4842]`, uniknięcie `subtable overflow` w `fontTools` + `setGlyphOrder` przed `glyf.glyphs`).
- `libre-bodoni.regular` (OTF CFF, 18/18 PL) i `LiberationSans` (18/18 PL, ale statyczny TMP 2/18 + ciasny fallback `512×512` zajęty w 89,6%).
- Plugin w runtime tworzy `DOMINICA_PL_Dynamic` z `data/DOMINICA-PL.ttf`, `LiberationSans_PL_Dynamic` z wewnętrznego `Font` `"LiberationSans"` (wpinane na indeks `0` `fallbackFontAssetTable`) oraz włącza `isMultiAtlasTexturesEnabled = true` na `libre-bodoni*`.

## Integracja i pakowanie
- Plugin `work/bepinex-src/ThePaleBeyondPL.cs` skompilowany przez `mcs 6.8.0.105` (`-nostdlib`) przeciw DLL gry i BepInEx 5.4.23.5 (0 błędów):
  - Harmony Prefix na `Ink.Runtime.Story(string)` (podmiana JSON > 1 MB),
  - Harmony Prefix na `TMP_Text.text` (setter) / `SetText` + `SceneManager.sceneLoaded` (słownik `ui_pl.tsv`).
- Paczka: `package/dist/ThePaleBeyond_PL_1.0.0-rc1.zip` (1,98 MB, 28 plików, tryb `--nakladka-zip`, `build.py` w wersji wymagającej `--nakladka-zip` przy niezgodności `extra_root_files` z `copy-installer`).
