# Fallen Aces — Unity 6000.3 / Mono, zewnętrzne TXT (AcesData) + DLL + BepInEx portable

Studio / seria: New Blood Interactive (—).
Silnik: Unity 6000.3.10f1, Mono (`FallenAces.CSharp.dll`, `Assembly-CSharp.dll`), Windows x64 (pod Linux/Proton wymagane `WINEDLLOVERRIDES="winhttp=n,b" %command%`); zasoby w `data.unity3d` (1,31 GB) i `AcesData/Texture Packages/sprites.bin` (425 MB).
Tekst: `AcesData/*.txt` (2794 wiersze), cele `objectives.tsv` (86), UI/HUD/obiekty/DLL (`ui.tsv`: 1099 wpisów).
Fonty: 4 atlasy TMP SDF łatane w runtime przez BepInEx 5.4.23.5 Mono (+ LiberationSans fallback), bez modyfikacji `data.unity3d`. Glosariusz: `../../../../glossary/references/fallen-aces.md`.
Źródło: `Fallen Aces_PolishTranslation` (`docs/ANALIZA.md`, `EKSTRAKCJA.md`, `FONT.md`, `REVIEW*.md`, `PAKOWANIE.md`, `POSTEP.md`, `PLAN_V02.md`), 2026-11-19.
Stan: v0.1 ukończone (3 rundy review, `błędy=0`), v0.2 RC3 (7 sprajtów graficznych) zbudowane i zainstalowane; test w grze potwierdzony na zrzutach ekranu użytkownika (dialogi, notatki, ładowanie, samouczki, obiekty, opcje; `SpriteReference.get_Sprite()` po poprawce w v0.2 RC2 do ponownego potwierdzenia w grze).

## Tekst i UI (`tools/acesdata.py`, `plugin/UiText.cs`)
- `AcesData`: `python3 tools/acesdata.py --build work/build-rc2` sprawdza SHA-256 oryginałów i buduje **688** zmienionych `.txt` oraz `objectives.tsv` (86 celów z `AddObjective` — klucze w skryptach pozostają EN). `AcesData/Bundles/defaultgroup_assets_all_*.bundle` (146 MB) zawiera wyłącznie 4 wewnętrzne nazwy materiałów (`Generic`, `Metal`, `Wood`, `trunk`).
- Obiekty świata bez `ingamename` (np. `Table Lamp`, `Generic Jar`) biorą nazwę wyświetlaną z pierwszego wpisu `sprites = "..."` w `AcesData/props.txt` (po odcięciu sufiksów liczbowych/`- Broken`).
- `UiText.cs`: ścisły słownik + `objectives.tsv` nie wystarcza dla napisów składanych. Wymagane:
  - hooki na `TMP_Text.text`, **wszystkie przeciążenia `SetText(string/StringBuilder)`**, `UnityEngine.UI.Text.text` oraz `OnEnable`;
  - obsługa szablonów `{0}`/`{1}`/`{2}` przez `Regex.IsMatch(en, @"\{\d+\}")` i mapowanie indeksów grup (`Chop Tutorial` używa `{1}` bez `{0}`);
  - obsługa prefiksów/sufiksów (`(Locked)`, `(Unlockable)`, `(Stackable)`, `(Unstorable)`, `(Broken)`, `(Out of stock)`, `(Requires Key)`, `(x{0})`, `({0} rounds)`, ` [Hold]`, `Completed: `), tagów `<color=...>` wokół nazwy obiektu oraz `</color>\n` po `Previous`/`Next`/`Close`/`Zoom In`/`Zoom Out`;
  - `FitUi()` (`enableAutoSizing` 72%–100%) na `TextMeshProUGUI`, bo wąskie ramki menu opcji powodują łamanie słów (`Wstec\nz`) i nakładanie się wierszy.

## Fonty (BepInEx Mono)
- `FallenAcesPL.cs` wczytuje `.txt` + `.raw` (Alpha8) i łata w runtime 4 atlasy TMP SDF (`Action Man`, `Broadway CG Regular`, `BrushScriptStd`, `JosefinSans-Regular`, 18/18 PL) — potwierdzone w `BepInEx/LogOutput.log` i na zrzutach ekranu w grze.

## Grafiki i wideo (v0.2)
- `AcesData/Texture Packages/sprites.bin` (425 MB, nagłówek `FATP`, stopka pod offsetem z bajtów `8..15`, 19 stron 4096×4096 DXT5, indeks `AcesData/Sprites/All/All.txt`): ekstrakcja 32 `background_sprite` bez ruszania archiwum.
- `SpriteSwap.cs`: `FallenAces.SpriteReference` trzyma `ImportedSprite`, nie `Sprite` — skuteczny hook to `Postfix` na `FallenAces.SpriteReference.get_Sprite()`, ładujący `sprites/*.png` z zachowaniem `pivot` i `pixelsPerUnit`.
- Przerywniki komiksowe z dymkami to **21 plików `.webm`** w `AcesData/Movies/` (2,2 GB) — dymki są wtopione w klatki wideo.
- Paczka: `package/installer/build.py` (`win-x64-mono`) → `FallenAces_PL_v0.2_RC3.zip` (729 plików, portable BepInEx + `AcesData`).
