# Fran Bow — Unity 2021.3 / Mono, Adventure Creator, BepInEx + Harmony na TMP_Text i SpriteRenderer

Studio / seria: Killmonday Games.
Silnik: Unity 2021.3.16f1, Mono x64 (Windows); w instalacji jest też osobny build GameMaker Legacy.
Tekst: MonoBehaviour `Fran Bow_SpeechManager` (`resources.assets`) — 8 423 wpisy; UI w scenach i `#US` DLL; słownik `pl.tsv` (9 446 wpisów w `1.1.1-rc2`) + 118 tekstur w `textures.bin` (91/93 `SpriteTranslation` + grafiki dodatkowe).
Fonty: 4 statyczne TMP bez PL → fallback `PL_Dynamic` z dynamicznego `Font` (`pala`) + `PL_Sans` z podzbioru `LiberationSans-PL.ttf` (5 KB) dla Księgi Eternusa.
Glosariusz: `../../../../glossary/references/fran-bow.md`.
Źródło: projekt `FranBow_PolishTranslation` (`docs/ENGINE-CASE.md`, `POSTEP.md`, `GRAFIKI.md`, `PAKOWANIE.md`), aktualizacja 2026-11-19.
Stan: wydanie `1.1.1-rc2` (pełny przekład, 3 rundy review — ocena 9,0/10, 118 tekstur, header PL); test w grze: start, fonty, wybrane sceny i dekodowanie 118/118 tekstur ✔, pełne przejście gry NIEPOTWIERDZONE.

## Gra i środowisko
- **Gra / AppID**: Fran Bow (Steam AppID: 362680), build 11189293 (2024-11-07).
- **Silnik**: Unity **2021.3.16f1**, Mono x64 (Windows); brak IL2CPP.
- **Framework gry**: Adventure Creator + TextMeshPro; 144 scen `level*`.
- **Dwa buildy w instalacji**: domyślny launch to `Fran Bow.exe` (Unity);
  `Fran Bow GameMaker/` (`data.win`, Game Maker Legacy) to osobna opcja startowa —
  nie lokalizować obu naraz.

## Tekst, AC twin-lines i lokalizacja
- **Baza linii gracza**: jeden MonoBehaviour `path_id 7690` (`Fran Bow_SpeechManager`) w `Fran Bow_Data/resources.assets` (raw 3 862 204 B); ciąg `int32 LE długość` + UTF-8 + padding do 4 B (80 072 stringów = 8 423 wpisy).
- **Układ wpisu**: `guard` → EN → `From: <kontekst>` → PT → FR → DE → RU → ES → EN2. EN2 to poprawiona wersja EN (2 742/8 423 różnic, np. „intriuing” → „intriguing”) — mapować oba warianty. Wpisy bez tłumaczeń nie mają kotwicy cyrylickiej (etykiety trzeba zbierać z całego strumienia osobno).
- **Brak typetree** dla większości MonoBehaviour w release → zapis assetów ryzykowny; teksty UI są w scenach (ActionListy AC) i w `Assembly-CSharp.dll` (`#US`: 1 540 stringów). Języki: EN, PT-BR, FR, DE, RU, ES — polski nakładką na EN (gra musi być w **English**).
- **Twin-lines w Adventure Creator**: ten sam dialog bywa w `SpeechManager` pod 2–3 różnymi ID dla różnych warunków sceny. Edycja pojedynczego ID daje niespójności — konieczne skanowanie z metadanymi mówcy (owner) i sceny z `resources.assets` oraz wspólny audyt linii-bliźniaków.

## Eksport / import (BepInEx 5 + Harmony)
- Eksport własnym parserem do TSV `id, EN, kontekst` (korpus bazowy: 9 327 unikalnych linii + 48 extra; po 3 rundach review i dodatkach w `1.1.1-rc2`: 9 446 wpisów w `pl.tsv`).
- **Nakładka BepInEx 5** (5.4.23.5) + Harmony patch `TMP_Text.text` (setter), `SetText`/`SetCharArray`, `UnityEngine.UI.Text`. Wymagany **x64 doorstop** (`winhttp.dll`), inaczej BepInEx nie ładuje się i brak `BepInEx/LogOutput.log`.
- Hooki zakładane lazy w `Update` (w `Awake` część typów nie istnieje); w `SceneManager.sceneLoaded` ponowna podmiana istniejących `Resources.FindObjectsOfTypeAll<TMP_Text>()`.
- Słownik w pluginie trzyma drugi indeks po `Trim()` (106 kluczy ma spacje na brzegach).

## Typografia
- 4 statyczne `TMP_FontAsset` (`LiberationSans SDF`, `LiberationSansMedicineBox`, `pala ExtendedASCII`, `pala Cyrillic`) mają 0–2/18 polskich glifów; `TMP_Settings` bez fallbacków.
- `Font` `pala`, `PALA`, `Arial` są dynamiczne (pełne PL); `Chunkfive` (`MenuInventoryBox`, `MenuDialogList`) nie ma 16/18 polskich liter (widoczność niepotwierdzona).
- **Rozwiązanie**: `TMP_FontAsset.CreateFontAsset(fontPala)` + `TryAddCharacters("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")` jako `PL_Dynamic` w `fallbackFontAssetTable` oraz `TMP_Settings.fallbackFontAssets` (getter — tylko `Add`, nie przypisywać listy).
- **Księga Eternusa**: dla `LiberationSans SDF` dodano `PL_Sans` z pliku `LiberationSans-PL.ttf` (podzbiór PL + znaki typograficzne, 5 KB, OFL) **jako pierwszy** na liście fallbacków, aby polskie znaki nie wpadały w Palatino. `HasCharacter` nie raportuje znaków z fallbacków — to normalne.

## Podmiana tekstur UI i grafik narracyjnych (`TextureSupport`)
- 91/93 zestawów `SpriteTranslation` + grafiki bez wariantów językowych (minigra Kamala Hunt, TV, tablice, rekwizyty) → łącznie 118 tekstur spakowanych do binarnego kontenera `FBPL2` (`textures.bin`, zlib RGBA odwrócone w pionie, dekodowane leniwie przy pierwszym użyciu).
- Hook `SpriteRenderer` / `Image` podmienia `.sprite` / `.overrideSprite` po nazwie oryginalnego sprite'a bez modyfikacji `.assets`.
- **Pułapki**:
  - UnityPy przycina sprite'y do widocznej zawartości (`textureRectOffset` bywa zawodny) — `extract_originals.py` szuka kadru w pełnej teksturze, a `build_textures.py` przywraca pełny prostokąt.
  - Animator zapisuje klatki z pominięciem settera `SpriteRenderer.sprite` → `AnimatedPrefixes` (`TextureSupport.cs`) ponawia podmianę w `LateUpdate`.

## Pułapki środowiska i dystrybucja
- `dotnet build` pada w sandboksie (`MSB3883`) → kompilacja `csc.dll` z plikiem `.rsp` (`plugin/build.sh`).
- Testy bez SendKeys: overlay pluginu (`dev.txt` / `probe.txt` / `goto.txt`), zrzuty `PrintWindow(PW_RENDERFULLCONTENT)`. Canvas overlay w `DontDestroyOnLoad` (gra ładuje sceny single-scene).
- Paczka `FranBow_PL_1.1.1-rc2.zip`: doorstop x64 + BepInEx 5.4.23.5 + `FranBowPL.dll` + `pl.tsv` (9 446 wpisów) + `textures.bin` (118 tekstur) + `LiberationSans-PL.ttf` + instalatory Win/Linux.
