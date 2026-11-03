# Indeks przypadków — czytaj w całości przed wyborem lekcji

Dopasuj po silniku/backendzie, systemie tekstu, rendererze fontów i studiu/serii; czytaj maks. 3 przypadki.
Ta sama seria lub autor → zacznij od glosariusza (`../../../../glossary/references/<plik>.md`).
„—” = nieustalone. Wynik: wydanie / w toku; „gra ✔” = działanie potwierdzone w grze.

| Przypadek | Gra | Studio / seria | Silnik (wersja, backend) | Tekst (format, system) | Fonty (renderer) | Glosariusz | Wynik |
|---|---|---|---|---|---|---|---|
| `ale-abbey.md` | Ale Abbey | Hyperstrange | Unity, IL2CPP; BepInEx 6 | TSV `GameTexts/*.txt` (mieszane CRLF/LF), PL w slocie IT | TMP bitmap + SDF; atlasy PL w pluginie | `ale-abbey.md` | wydanie 1.0, gra ✔ |
| `anvil-saga.md` | Anvil Saga | — | Unity 2019.2, Mono | JSON/TextAsset, Locale `L.G` | TMP | — | wydanie 0.1.0 |
| `arco.md` | Arco | — | LÖVE 11.4 (Lua 5.1), fused EXE + ZIP | `locale/translations.csv` (TSV, kolumna `pl`) | TTF | — | gra ✔ |
| `axiom-verge.md` | Axiom Verge | Thomas Happ / seria Axiom Verge | MonoGame/FNA (.NET) | XML w ZIP osadzonym w EXE | XNB SpriteFont (bitmapa) | `axiom-verge.md` | gra ✔ |
| `batman-the-enemy-within.md` | Batman: The Enemy Within | Telltale Games / seria Batman – The Telltale Series (cz. 2) | Telltale Tool T3 | `.landb` w `.ttarch2` | fonty Telltale (txmesh) — podmiana na fonty z projektu RU | `batman-the-enemy-within.md` | RC9, znaki PL w grze ✔ |
| `beacon-pines.md` | Beacon Pines | Hiding Spot | Unity 2021.3, Mono; BepInEx | własny skrypt (lukascript) CSV/JSON | TMP SDF dynamiczny | — | RC9 + BepInEx |
| `blue-prince.md` | Blue Prince | Dogubomb / Raw Fury | Unity 6000.0, IL2CPP; BepInEx 6 | XUnity.AutoTranslator (słownik EN=PL) | TMP SDF statyczny | `blue-prince.md` | w toku |
| `bloomtown.md` | Bloomtown: A Different Story | Lazy Bear Games | Unity 2022.3, Mono, Addressables | JSON w bundle | TMP SDF | — | RC6 |
| `bug-fables.md` | Bug Fables | Moonsprout Games | Unity 2018.4, Mono | TextAsset `dialogues*` (PL w slocie ES) | TMP + BMFont | `bug-fables.md` | RC3, review ukończone |
| `cassette-beasts.md` | Cassette Beasts | Bytten Studio / Raw Fury | Godot 3.5.1, PCK | PHashTranslation (`.translation`, smaz) | TTF dynamiczne + font bitmapowy | `cassette-beasts.md` | RC 0.9.2, 3 rundy review, zainstalowane |
| `crypt-custodian.md` | Crypt Custodian | Kyle Thompson (autor Islets) | GameMaker YYC x64 | `translations.ini` (PL w `[english]`) | bitmapowe GM w `data.win` (UMT) | `crypt-custodian.md` | beta 1.0, gra ✔ |
| `day-of-the-tentacle-remastered.md` | Day of the Tentacle Remastered | Double Fine / seria Maniac Mansion | własny (ELF/EXE), LPAK | `.info`, ClassicLoc, credits binarne | bitmapowe `.info` + CHAR Classic | `day-of-the-tentacle-remastered.md` | RC3 Linux + GOG |
| `deaths-gambit.md` | Death's Gambit: Afterlife | White Rabbit | GameMaker YYC | C-stringi w `.data` EXE | bitmapowe GM | `deaths-gambit.md` | RC2 |
| `eastward.md` | Eastward | Pixpil / Chucklefish | MOAI / Lua 5.1 | Lua w PAK | TTF/OTF + atlasy | — | RC2 |
| `emberville-demo.md` | Emberville Demo | — | Unity 6000.1, Mono, Addressables | Unity Localization (`m_TableData`) | TMP dynamiczny | `emberville-demo.md` | — |
| `fallen-aces.md` | Fallen Aces | — | Unity 6000.3, Mono (`data.unity3d`) | TXT `AcesData` + `ldstr` DLL | TMP SDF statyczny | `fallen-aces.md` | w toku |
| `fran-bow.md` | Fran Bow | Killmonday Games | Unity 2021.3, Mono; BepInEx 5 | MonoBehaviour SpeechManager + Harmony na `TMP_Text` | TMP fallback z dynamicznego `Font` | `fran-bow.md` | w toku, próbka w grze ✔ |
| `islets.md` | Islets | Kyle Thompson / Armor Games (autor Crypt Custodian) | GameMaker VM x86 | wielojęzyczny `translation_islets.ini` | bitmapowe GM w `data.win` + Scribble z `.yy` (3 fonty, rekord in-place) | `islets.md` | RC13, menu ✔, intro/dialogi niepotw. |
| `keep-driving.md` | Keep Driving | — | GameMaker YYC x64 | Lyre 2.2.1 (CSV + binarny NSV) | rastrowe GM w `data.win` | `keep-driving.md` | przekład ukończony |
| `lil-guardsman.md` | Lil' Guardsman | Hilltop Studios | Unity 2021.3, Mono, Addressables | Yarn `_stringTable` | TMP | — | — |
| `metal-slug-tactics.md` | Metal Slug Tactics | Leikir Studio / Dotemu / seria Metal Slug | Unity 2022.3, Mono, Addressables | JSON/Ink | TMP SDF | — | gra ✔ |
| `monster-sanctuary.md` | Monster Sanctuary | Moi Rai Games / Team17 | Unity 2018.4, Mono; BepInEx 5 (.NET 4.7.2) | MonoBehaviour `WorldData.LocaData` (JSON inject) | 2D Toolkit (tk2d) bitmapa `atlas0` | `monster-sanctuary.md` | RC3, 3 rundy review, gra ✔ |
| `monster-train.md` | Monster Train | Shiny Shoe / seria Monster Train (cz. 1) | Unity 2019.4, Mono, Addressables | I2 Localization + Ink | MT Rail Display PL + Caveat TMP | `monster-train.md` | 0.1.0-rc2 |
| `monster-train-2.md` | Monster Train 2 | Shiny Shoe / seria Monster Train (cz. 2) | Unity 2022.3, Mono, Addressables | I2 Localization + Ink | TMP SDF dynamiczny (atlasy inline) | `monster-train-2.md` | RC2, start gry ✔ |
| `party-hard.md` | Party Hard | Pinokl Games / tinyBuild / seria Party Hard | Unity 5.4, Mono (Linux) | XML/TextAsset | BMFont + TMP | — | RC4 |
| `pokemon-bd-udpre.md` | Pokémon Brilliant Diamond (uDPRE) | ILCA / The Pokémon Company; port uDPR | Unity 2019.4, IL2CPP (z narzędziami projektu) | MSBT przez CLI `uDPRE.exe json` | TMP SDF + dynamiczny fallback z OTF (CFF) | `pokemon-bd-udpre.md` | 0.9.3-rc3, znaki PL w grze ✔ |
| `queens-domain-demo.md` | Queen's Domain Demo | — | Unreal Engine 4.27, Pak v11 | Locres v3 | `.ufont` CFF (Rockwell — patrz korekta) | `queens-domain-demo.md` | 1.1-rc1 |
| `romancing-saga-2-revenge-of-the-seven.md` | Romancing SaGa 2: Revenge of the Seven | Square Enix / seria SaGa | Unreal Engine 4.27, IoStore + Pak | Locres | `.ufont` (4 kroje) | `romancing-saga-2-revenge-of-the-seven.md` | wydanie, gra ✔ |
| `roots-of-pacha.md` | Roots of Pacha | Soda Den / Crytivo | Unity, Mono, Addressables | JSON/TextAsset | TMP dynamiczny | `roots-of-pacha.md` | — |
| `shovel-knight.md` | Shovel Knight: Treasure Trove | Yacht Club Games / seria Shovel Knight | własny C++ (PAK) | PAK + STL | AngelCode BMFont | `shovel-knight.md` | wydanie, poprawki po zrzutach |
| `simulacra2.md` | SIMULACRA 2 | Kaigan Games / seria SIMULACRA | Unity 2019.2, IL2CPP | JSON | TMP SDF | — | — |
| `slender-threads.md` | Slender Threads | Blyts | Unity 6000.0, Mono (Linux) | Yarn + CSV | TMP SDF (źródła TTF) | — | RC2 |
| `the-crimson-diamond.md` | The Crimson Diamond | Julia Minamata | AGS 3.6.1 | `game28.dta` / TRA | fonty TextVenture (bitmapa/TTF) | — | RC1, runtime niepotw. |
| `the-seance-of-blake-manor.md` | The Seance of Blake Manor | Spooky Doorway | Unity, Mono; BepInEx 5 | Dialogue System (`conv:entry`) + UI + CSV | TMP fallback z TTF | `the-seance-of-blake-manor.md` | wydanie 1.2.1 |
| `toem.md` | TOEM | Something We Made | Unity 2019.4, IL2CPP | TextAsset/JSON | TMP dynamiczny | — | RC6, gra ✔ |
| `gra-flash-1.md` | Gra Flash (SWF) #1 | — | Flash AS2 (AVM1), SWF | rekordy AS2 + DefineEditText (FFDec) | fonty osadzone w SWF | — | RC1 |
| `gra-renpy-1.md` | Gra Ren'Py #1 | — | Ren'Py 8.3.7 | `tl/*.rpyc` w RPA (dopisanie do archiwum) | TTF (pełne PL) | — | ukończone |
| `gra-renpy-2.md` | Gra Ren'Py #2 | — | Ren'Py 8.3.7 | luźne `tl/*.rpy` nad RPA, korekta MT | TTF | — | 1.0-rc1 |
| `gra-renpy-3.md` | Gra Ren'Py #3 | — | Ren'Py 8.3.7 | przekład od zera z AST + filtr UI + mod startowy | Rajdhani (pełne PL) | — | 0.1.0-rc1 |
| `gra-unity-webgl-1.md` | Gra Unity WebGL #1 | — | Unity 2020.2 WebGL, IL2CPP | UnityWebData1.0, MonoBehaviour bez typetree | TMP SDF + legacy dynamiczne | — | zintegrowane |
