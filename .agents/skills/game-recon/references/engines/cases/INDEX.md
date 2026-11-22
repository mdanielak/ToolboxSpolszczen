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
| `dragon-quest-iii-hd-2d-remake.md` | DRAGON QUEST III HD-2D Remake | Square Enix / Artdink / seria Dragon Quest | Unreal Engine 4.27, Pak v3 (AES-256 + Oodle) | DataTable (.uasset/.uexp, 116 tabel) | PlantinMTPro + AvenirNextW1G (natywne PL) + OgonekFix CFF/OTF | `dragon-quest-iii-hd-2d-remake.md` | wydanie 1.0, pełne review ✔ |
| `eastward.md` | Eastward | Pixpil / Chucklefish | MOAI / Lua 5.1 | Lua w PAK | TTF/OTF + atlasy | — | RC2 |
| `emberville-demo.md` | Emberville Demo | — | Unity 6000.1, Mono, Addressables | Unity Localization (`m_TableData`) | TMP dynamiczny | `emberville-demo.md` | — |
| `enigma-of-fear.md` | Enigma of Fear | Dumativa, Cellbit / Nuuvem Inc. (seria Ordem Paranormal) | Unity 6000.3, IL2CPP | I2 Localization (`I2Languages`, 18 854 termy), Slot 1 (`en-US`) jako „Polski” | TMP SDF w `.resS` + 158 fontów wektorowych + 250 tekstur DXT1/5 | `enigma-of-fear.md` | wydanie 1.0, gra ✔ |
| `fallen-aces.md` | Fallen Aces | New Blood Interactive | Unity 6000.3, Mono (`data.unity3d`) | TXT `AcesData` + `ldstr` DLL + `ui.tsv` | BepInEx runtime TMP SDF (4 atlasy) | `fallen-aces.md` | v0.1 gotowe (v0.2 w toku) |
| `fran-bow.md` | Fran Bow | Killmonday Games | Unity 2021.3, Mono; BepInEx 5 | MonoBehaviour SpeechManager + Harmony na `TMP_Text` + 118 tekstur FBPL2 | TMP fallback (`pala` runtime + `LiberationSans-PL.ttf`) | `fran-bow.md` | wydanie 1.1.1-rc2, 3 rundy review, gra ✔ (bez pełnego przejścia) |
| `ion-fury.md` | Ion Fury | Voidpoint / 3D Realms | EDuke32 (Build), natywny Linux | CON + DEF `localization`, luźne pliki nad GRP | kafle ART + `tilefont` (nowe glify PNG) | `ion-fury.md` | 1.0.0-rc10, glify zaakceptowane, runtime NIEPOTWIERDZONE |
| `islets.md` | Islets | Kyle Thompson / Armor Games (autor Crypt Custodian) | GameMaker VM x86 | wielojęzyczny `translation_islets.ini` | bitmapowe GM w `data.win` + Scribble z `.yy` (3 fonty, rekord in-place) | `islets.md` | RC13, menu ✔, intro/dialogi niepotw. |
| `keep-driving.md` | Keep Driving | — | GameMaker YYC x64 | Lyre 2.2.1 (CSV + binarny NSV) | rastrowe GM w `data.win` | `keep-driving.md` | przekład ukończony |
| `lil-guardsman.md` | Lil' Guardsman | Hilltop Studios | Unity 2021.3, Mono, Addressables | Yarn `_stringTable` | TMP | — | — |
| `metal-slug-tactics.md` | Metal Slug Tactics | Leikir Studio / Dotemu / seria Metal Slug | Unity 2022.3, Mono, Addressables | JSON/Ink | TMP SDF | — | gra ✔ |
| `milki-delivery.md` | Milki Delivery | DootTinyGames | Unity 6000.0, Mono (Linux); BepInEx 5 | `data.unity3d` MonoBehaviour + `TextMeshProUGUI` + `#US` DLL (2392 wpisy) | TMP SDF statyczny (`2/18` PL) + dynamiczne TTF/OTF `CreateFontAsset` | `milki-delivery.md` | 1.0.0-rc1, runtime niepotw. |
| `monster-sanctuary.md` | Monster Sanctuary | Moi Rai Games / Team17 | Unity 2018.4, Mono; BepInEx 5 (.NET 4.7.2) | MonoBehaviour `WorldData.LocaData` (JSON inject + nakładki opcjonalne) | 2D Toolkit (tk2d) 5 fontów per-font, `atlas0` | `monster-sanctuary.md` | v1.0, 10 rund review, Linux zero-config ✔ |
| `monster-train.md` | Monster Train | Shiny Shoe / seria Monster Train (cz. 1) | Unity 2019.4, Mono, Addressables | I2 Localization + Ink | MT Rail Display PL + Caveat TMP | `monster-train.md` | 0.1.0-rc2 |
| `monster-train-2.md` | Monster Train 2 | Shiny Shoe / seria Monster Train (cz. 2) | Unity 2022.3, Mono, Addressables | I2 Localization + Ink | TMP SDF dynamiczny (atlasy inline) | `monster-train-2.md` | RC2, start gry ✔ |
| `party-hard.md` | Party Hard | Pinokl Games / tinyBuild / seria Party Hard | Unity 5.4, Mono (Linux) | XML/TextAsset | BMFont + TMP | — | RC4 |
| `pokemon-bd-udpre.md` | Pokémon Brilliant Diamond (uDPRE) | ILCA / The Pokémon Company; port uDPR | Unity 2019.4, IL2CPP (z narzędziami projektu) | MSBT przez CLI `uDPRE.exe json` | TMP SDF + dynamiczny fallback z OTF (CFF) | `pokemon-bd-udpre.md` | 0.9.3-rc3, znaki PL w grze ✔ |
| `queens-domain-demo.md` | Queen's Domain Demo | — | Unreal Engine 4.27, Pak v11 | Locres v3 | `.ufont` CFF (Rockwell — patrz korekta) | `queens-domain-demo.md` | 1.1-rc1 |
| `romancing-saga-2-revenge-of-the-seven.md` | Romancing SaGa 2: Revenge of the Seven | Square Enix / Xeen / seria SaGa | Unreal Engine 4.27, IoStore + Pak v11 (Oodle) | Locres v3 (`LD_GameText`) + `DT_TextTable` w IoStore | `.ufont` TrueType (4 kroje, +16 glifów PL) | `romancing-saga-2-revenge-of-the-seven.md` | wydanie 1.0 (9 rund review, D-1…D-24), gra ✔ |
| `roots-of-pacha.md` | Roots of Pacha | Soda Den / Crytivo | Unity, Mono, Addressables | JSON/TextAsset | TMP dynamiczny | `roots-of-pacha.md` | — |
| `shovel-knight.md` | Shovel Knight: Treasure Trove | Yacht Club Games / seria Shovel Knight | własny C++ (PAK) | PAK + STL | AngelCode BMFont | `shovel-knight.md` | wydanie, poprawki po zrzutach |
| `simulacra2.md` | SIMULACRA 2 | Kaigan Games / seria SIMULACRA | Unity 2019.2, IL2CPP | JSON | TMP SDF | — | — |
| `slender-threads.md` | Slender Threads | Blyts | Unity 6000.0, Mono (Linux) | Yarn + CSV | TMP SDF (źródła TTF) | — | RC2 |
| `the-crimson-diamond.md` | The Crimson Diamond | Julia Minamata | AGS 3.6.1 | `game28.dta` / TRA | fonty TextVenture (bitmapa/TTF) | — | RC1, runtime niepotw. |
| `the-excavation-of-hobs-barrow.md` | The Excavation of Hob's Barrow | Cloak and Dagger Games / Wadjet Eye Games | AGS 3.6.1.35 (Linux/Windows) | `game28.dta` / `Polish.tra` (UTF-8) | 14× TTF + 1× WFN (FreeType, spritefont neutralizowany) | `the-excavation-of-hobs-barrow.md` | wydanie 1.0.0-rc1, gra ✔ |
| `the-seance-of-blake-manor.md` | The Seance of Blake Manor | Spooky Doorway | Unity, Mono; BepInEx 5 | Dialogue System (`conv:entry`) + UI + CSV | TMP fallback z TTF | `the-seance-of-blake-manor.md` | wydanie 1.2.1 |
| `toem.md` | TOEM | Something We Made | Unity 2019.4, IL2CPP | TextAsset/JSON | TMP dynamiczny | — | RC6, gra ✔ |
| `gra-flash-1.md` | Gra Flash (SWF) #1 | — | Flash AS2 (AVM1), SWF | rekordy AS2 + DefineEditText (FFDec) | fonty osadzone w SWF | — | RC1 |
| `gra-renpy-1.md` | Gra Ren'Py #1 | — | Ren'Py 8.3.7 | `tl/*.rpyc` w RPA (dopisanie do archiwum) | TTF (pełne PL) | — | ukończone |
| `gra-renpy-2.md` | Gra Ren'Py #2 | — | Ren'Py 8.3.7 | luźne `tl/*.rpy` nad RPA, korekta MT | TTF | — | 1.0-rc1 |
| `gra-renpy-3.md` | Gra Ren'Py #3 | — | Ren'Py 8.3.7 | przekład od zera z AST + filtr UI + mod startowy | Rajdhani (pełne PL) | — | 0.1.0-rc1 |
| `gra-unity-webgl-1.md` | Gra Unity WebGL #1 | — | Unity 2020.2 WebGL, IL2CPP | UnityWebData1.0, MonoBehaviour bez typetree | TMP SDF + legacy dynamiczne | — | zintegrowane |
| `troubleshooter-abandoned-children.md` | TROUBLESHOOTER: Abandoned Children | Dandylion | własny klient ProtoLion (OGRE/CEGUI/Lua), Windows x64 przez Proton | `.dic` (TSV UTF-8, Keyword + Text) w Package AES-CBC→ZIP→XML + Lua/layout/JPG | CEGUI FreeType: NotoSansCJKkr (CFF 65 535 glifów, puste sloty) + HemiHead (pełne PL) | `troubleshooter-abandoned-children.md` | 0.1.0-rc5 (ocena 9,5/10), runtime niepotw. |
| `the-temple-of-elemental-evil.md` | The Temple of Elemental Evil | Troika Games / Atari | Troika Engine + TemplePlus | MES ({id}{text}) + DLG (CP1250) | TIG bitmapy (.fnt/.fntart) | `the-temple-of-elemental-evil.md` | wydanie 1.0.0, zainstalowane lokalnie |
| `metroid-dread.md` | Metroid Dread | MercurySteam / Nintendo | Mercury Engine (SwitchRecomp) | BTXT (`us_english.txt`, `credits.txt`) | MFNT + MUCT + MTXT (occ_atlas DXT5) | `metroid-dread.md` | wydanie 1.0, 4 rundy review, gra ✔ |
| `ender-lilies.md` | ENDER LILIES: Quietus of the Knights | Live Wire / Adglobe | Unreal Engine 4.26 (Linux native), Pak v11 + IoStore | Locres v3 (`StringTables` `en`+`en-US`, `Subtitles`) | `FOT-PearlStd-L.ufont` (CFF CID-keyed) + `OgonekFix` | `ender-lilies.md` | wydanie 1.0.0-rc3, zainstalowane, runtime niepotw. |
| `ender-magnolia.md` | ENDER MAGNOLIA: Bloom in the Mist | Live Wire / Adglobe (seria ENDER) | Unreal Engine 5 (Win64), Pak v11 (Oodle) + IoStore | Locres v3 (`Game` + `Event` `en-US`, 3744 wpisy) | `FOT-PearlStd-L.ufont` (CFF CID-keyed, własne ogonki + krótkie kreski CFF) | `ender-magnolia.md` | wydanie 1.0.0-rc1, runtime niepotw. |
| `the-last-gas-station.md` | The Last Gas Station | Alawar | Unity 6000.3.8f1, IL2CPP | I2 Localization (`I2Languages`, 4470 wpisów EN), slot `en` | TMP SDF (`Ermilov-bold` z FontPL v2 + `PixeloidMono` Dynamic) | `the-last-gas-station.md` | wydanie 1.0.0-rc5 + BepInEx 6 + Dynamic Patcher (ocena 9,0/10) |
| `the-pale-beyond.md` | The Pale Beyond | Bellular Studios / Fellow Traveller | Unity 2021.3.45f2, Mono; BepInEx 5 | Ink JSON (`ThePaleBeyondAlphaScript`, 38 263) + `level0/1` + `#US` DLL (151) | TMP Dynamic (`DOMINICA-PL` FontPL v2 + `libre-bodoni` + `LiberationSans_PL_Dynamic`) | `the-pale-beyond.md` | wydanie 1.0.0-rc3 (ocena 9.0/10), runtime niepotw. |
| `windblown.md` | Windblown | Motion Twin | Unity 6000.3f1, IL2CPP, Addressables 2.9.1 | Unity Localization (`19` tabel `StringTable *_en`, `7 198` wpisów, slot `en`) | TMP SDF (`LTMuseum-*` `FontPL v2` Hybrid SDF, `SofiaSans*` inline `Alpha8` + `MultiAtlas`, `LiberationSans`) | `windblown.md` | wydanie 1.0.0-rc1 (offline ✔, runtime niepotw.) |
| `mina-the-hollower.md` | Mina the Hollower | Yacht Club Games (studio jak Shovel Knight, inny świat) | własny C++ (YCD `*.pak.yc`) | STB (kolumna English) | bitmapowe `.font.yc` (oryginał ma PL) | `mina-the-hollower.md` | wydanie 0.9-rc1 |
