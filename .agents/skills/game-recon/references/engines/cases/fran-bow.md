# Fran Bow — Unity 2021.3 / Mono, Adventure Creator, BepInEx + Harmony na TMP_Text, fallback TMP z dynamicznego fontu

Studio / seria: Killmonday Games.
Silnik: Unity 2021.3.16f1, Mono x64 (Windows); w instalacji jest też osobny build GameMaker Legacy.
Tekst: MonoBehaviour `Fran Bow_SpeechManager` (resources.assets) — 8423 wpisy; UI w scenach i `#US` DLL.
Fonty: TMP statyczne bez PL → fallback TMP tworzony w runtime z dynamicznego `Font`. Glosariusz: `../../../../glossary/references/fran-bow.md`.
Źródło: projekt `FranBow_PolishTranslation` (`docs/ENGINE-CASE.md`, `POSTEP.md`), 2026-11-01.
Stan: próbka zaakceptowana w grze (zrzuty), font działa w runtime; pełny przekład w toku.

## Gra i środowisko
- **Gra / AppID**: Fran Bow (Steam AppID: 362680), build 11189293 (2024-11-07).
- **Silnik**: Unity **2021.3.16f1**, Mono x64 (Windows); brak IL2CPP.
- **Framework gry**: Adventure Creator + TextMeshPro; 144 scen `level*`.
- **Dwa buildy w instalacji**: domyślny launch to `Fran Bow.exe` (Unity);
  `Fran Bow GameMaker/` (data.win, Game Maker Legacy) to osobna opcja startowa —
  nie lokalizować obu naraz.

## Tekst i lokalizacja
- **Cała baza linii gracza**: jeden MonoBehaviour `path_id 7690`
  (`Fran Bow_SpeechManager`) w `Fran Bow_Data/resources.assets`, raw 3 862 204 B.
- **Serializacja**: ciąg `int32 LE długość` + UTF-8 + padding do 4 B;
  80 072 stringów = 8 423 wpisów.
- **Układ wpisu**: `guard` („GO TO ActionSHowThoughtsText.cs IMMEDIATELY IF YOU EVER
  SEE THIS TEXT!”) → EN → `From: <kontekst>` → PT → FR → DE → RU → ES → EN2.
  EN2 to poprawiona wersja EN (2 742/8 423 różnic, np. „intriuing” → „intriguing”) —
  mapować oba warianty.
- **Wpisy bez tłumaczeń** (tylko EN + `From:`) nie mają kotwicy cyrylickiej —
  etykiety trzeba zbierać z całego strumienia osobno, inaczej wypadają z korpusu.
- **Brak typetree** dla większości MonoBehaviour w release → zapis assetów ryzykowny;
  teksty UI są w scenach (ActionListy AC) i w `Assembly-CSharp.dll`
  (#US: 1540 stringów — rozdziały, osiągnięcia Steam, komendy debug).
- **Języki w grze**: EN, PT-BR, FR, DE, RU, ES — polski trzeba dodać nakładką na EN.
- Korpus: 9 327 unikalnych linii = 398 465 znaków (+48 stringów extra).

## Eksport / import — sprawdzony wariant
- Eksport własnym parserem (int32+UTF-8+padding) do TSV `id, EN, kontekst`,
  batchowanie po ~12 tys. znaków.
- **Nakładka BepInEx 5** + Harmony patch `TMP_Text.text` (setter),
  `SetText`/`SetCharArray`, `UnityEngine.UI.Text`; słownik TSV `EN<TAB>PL`, escape `\n`.
- Patch trzeba założyć po załadowaniu typów (lazy w `Update`) — w `Awake` część typów nie istnieje.
- Teksty ustawione przed hookami zostają po angielsku → w `SceneManager.sceneLoaded`
  przejść `Resources.FindObjectsOfTypeAll<TMP_Text>()` i podmienić ponownie
  (`refreshed texts: 10`).
- Wymagany **x64 doorstop** (`winhttp.dll`), inaczej BepInEx w ogóle się nie wstrzykuje
  i nie ma `BepInEx/LogOutput.log` (objaw: gra startuje, log nie powstaje).
- W słowniku bywa 106 kluczy z białymi znakami na brzegach → plugin trzyma drugi słownik
  po `Trim()`, inaczej tekst przycięty przez grę nie trafia w klucz.

## Typografia
- 4 statyczne `TMP_FontAsset` (`LiberationSans SDF`, `LiberationSansMedicineBox`,
  `pala ExtendedASCII`, `pala Cyrillic`) — każdy 0–2/18 polskich glifów;
  `TMP_Settings` bez fallbacków.
- Obiekty `Font` (`pala`, `PALA`, `Chunkfive`, `Arial`) są dynamiczne i mają pełne PL.
- **Rozwiązanie bez podmiany assetów**: `TMP_FontAsset.CreateFontAsset(fontPala)` +
  `TryAddCharacters("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")`, potem `Add` do `fallbackFontAssetTable`
  każdego assetu TMP i do `TMP_Settings.fallbackFontAssets` (getter — nie przypisywać
  nowej listy, pole tylko do odczytu). Zachowuje oryginalny krój;
  `HasCharacter` nadal zwraca false (fallback nie jest w nim widoczny) — to nie błąd.

## Pułapki środowiska (Windows, sandbox)
- `dotnet build` pada (`MSB3883`, odmowa dostępu w `Microsoft.CSharp.Core.targets`) →
  kompilować `csc.dll` z plikiem `.rsp`; każda ścieżka i `-out:` w cudzysłowach.
- Wstrzykiwanie klawiszy/myszy do okna gry nie działa; weryfikacja przez overlay
  pluginu i `PrintWindow(PW_RENDERFULLCONTENT)` zamiast `CopyFromScreen`
  (ten drugi łapie obce okna).
- Canvas overlay trzeba opakować w `DontDestroyOnLoad` — gra ładuje sceny w trybie
  single-scene i niszczy canvas.

## Dystrybucja
- ZIP: `winhttp.dll` + `doorstop_config.ini` + `BepInEx/core` (5.4.23.5) + plugin +
  `pl.tsv` (9 375 wpisów), ~0,9 MB; font nie jest potrzebny w paczce
  (dynamiczny z assetów gry).
- Test przyjęcia: świeża instalacja z ZIP → `loaded entries: 9375`,
  `PL fallback registered in 5 list(s)`, patch zamienia postawione linie EN na PL.


## Podmiana tekstur UI i grafiki narracyjnej (TextureSupport)
- **Problem:** Niektóre elementy tekstowe (przyciski menu, nagłówki rozdziałów, listy fabularne jak spr_gracelettext_eng) są rastrowymi sprajtami 2D, nie komponentami Text/TMP.
- **Rozwiązanie runtime BepInEx:** Hook w SpriteRenderer / Image z ładowaniem binarnych tekstur PNG/DDS z 	extures.bin w locie (rozpoznawanie po nazwie oryginalnego Sprite'a i podmiana .sprite / .overrideSprite).
- **Efekt:** Pełne spolszczenie bez dotykania archiwów assetów Unity (.assets / bundles).

## Weryfikacja kontekstowa i twin-lines w Adventure Creator
- **Pułapka AC:** Ten sam dialog może występować w bazie SpeechManager pod 2–3 różnymi ID dla odmiennych warunków sceny (tzw. twin-lines). Modyfikacja pojedynczego ID powoduje niespójności w grze.
- **Rozwiązanie:** Skanowanie i patchowanie z uwzględnieniem metadanych mówcy (owner) i sceny z 
esources.assets, a także automatyczne łączenie i audyt wszystkich linii-bliźniaków.
