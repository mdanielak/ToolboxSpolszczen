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

## 0.3.1-rc3 — Steam 1411910, build 25148041, Windows x64

- Unity 6000.3.10f1 Mono, BepInEx 5.4.23.5. Paczka zawiera 688 TXT, 86 celów, cztery atlasy TMP, 35 grafik oraz 327 napisów do 19 filmów. ZIP sprawdzono według manifestu i zainstalowano na kopii zachowującej istniejący mod. Gra i Proton nie były weryfikowane bezpośrednio z tego ZIP-a.
- `data.unity3d`: wyciągaj pojedyncze węzły po indeksie UnityFS narzędziem `tools/unityfs_select.py`. Do odczytu podpisów z `VoiceLines` wystarczą obiekty serializowane i skrypty metadanych. Niestandardowa pisownia pola `_defaultChracterName` odpowiada temu buildowi.
- Folder napisów identyfikuje zestaw głosu, a widoczny podpis pochodzi z `VoiceLines.DefaultCharacterName`. Sprawdź wartości serializowane i dokładny format wyświetlany przez TMP. W tej grze to etykieta w tagu koloru, dwukropek i treść. Tłumacz sam podpis, zachowując treść, kolor i imiona własne. Odczyt wykazał 23 niepuste wartości, 13 tłumaczonych i 10 zachowanych.
- Ekstrakcja napisów zakotwiczona na początku wiersza pomija dalsze segmenty z własnymi znacznikami czasu. Czytaj wszystkie tokeny napisów, pomijając oddzielne argumenty wyrażeń i komentarze. Napraw położenie błędnego cudzysłowu przed translacją i zachowaj ID istniejących segmentów. Porównanie całych 511 plików wykazało brak jednego segmentu i skrócenie innego. Po poprawce eksport zawiera 2139 segmentów.
- Przeszukuj pola metadanych obiektów mapy, w tym nazwy i opisy kluczy, nazwy postaci oraz polecenia specjalnych interakcji. Dane te mogą omijać eksport zasobów menu, a pojawiać się w dzienniku i komunikacie podniesienia. Klucz akcji i identyfikator blokady pozostają używane przez grę.
- Porównuj złożone komunikaty w formie końcowej. Kwotę, nazwę zmienionego klawisza, tryb QTE, prefiks koloru i inne argumenty dynamiczne obejmij testem. Gdy gra używa pola wyświetlacza jako identyfikatora, zachowaj wartość źródłową przy porównaniach. RC3 przechowuje oryginalny czasownik przy recyklingu elementów `ControlPrompt`.
- Windows zarejestrował 0xc0000005 w `UnityPlayer.dll` przez `Image.GenerateSprite` → `Sprite.get_vertices`. `RawImage` odziedziczył `MaskableGraphic.OnEnable`, ale prefiks zakładał typ pochodny. Podpięcie deklaracji klasy bazowej z typem `MaskableGraphic` i ograniczenie zapisu tekstury do faktycznego `RawImage` usunęło błędną sygnaturę. Test poza grą przeszedł, a użytkownik pokazał ekran statystyk po lokalnej poprawce.
- Szyldy geometrii pochodzą z archiwum FATP `coretextures.bin`, a nie z atlasu sprajtów. W RC3 oryginalne odwołania przyjmują polskie tekstury z nakładki za pomocą `TexturePackageLoader.TryGetTexturePreNormalized`. Dobór rozmiarów i obecność w paczce sprawdzono. Widok w grze: NIEPOTWIERDZONE.
- Przy lokalizacji wskazówki graficznej porównaj ją z oryginałem w pełnym powiększeniu. Na skanie gazety kolumna cyfr była integralna z zagadką. Użytkownik zaakceptował poprawiony PNG. Kompozyt zachował rozmiar i kanał alfa, a pliki źródłowy, lokalny i wydany zweryfikowano sumami.
