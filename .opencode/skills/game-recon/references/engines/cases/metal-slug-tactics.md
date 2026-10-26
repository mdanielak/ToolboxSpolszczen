# Metal Slug Tactics — Unity 2022.3.62f2 / Mono, Windows x64 Steam (Proton) (2026-10-21; aktualizacja 2026-10-26)

Build: AppID 1590760, Unity 2022.3.62f2, Mono (MonoBleedingEdge + Managed/), Windows x64,
uruchamiany przez Proton. build-guid c3a151c4bc92432197c8d360cae3905f. UnityPy 1.25.4.

## Silnik i miejsce tekstu
- **Unity Localization 1.4.5 + Addressables.** Teksty w String Tables w bundlach
  `StreamingAssets/aa/StandaloneWindows64/localization-string-tables-<lang>_assets_all.bundle`.
- 12 lokali (en-US, de, es, fr, pt-BR, zh-CN/TW, ja, ko + Pseudo/fr-DEV), **brak pl**.
- EN: 24 tabele StringTable, 7701 wpisów, **5273 niepustych** (realny zakres). Puste w EN:
  `DialogCampaign` (2206) i `DialogMacro` (1) — pominąć. Największe: Dialog Campaign Main 1738,
  Abilities 993, DialogStoryArc 567, DialogMission 320.
- Klucz importu: `m_Id` (Int64, stabilny) + `m_Localized`. Nazwa kolekcji = `m_Name` bez `_en-US`.
  **PUŁAPKA:** tabela „TacticMap Character" ma SPACJĘ w TableCollectionName, nie podkreślenie.
  Nazwa pliku z `_` nie równa się nazwie kolekcji — mapowanie w runtime po `TableCollectionName`
  musi używać spacji, inaczej 252 wpisy nie trafią. Wykryte testem zgodności pl.json↔gra.
- Placeholdery: `{Keywords.X}`, `{Leader.Gender:choose(F|M):..|..}`, warunki `{X:cond:..}`,
  `{X:choose(0):..}`, rich text `<style="Indent1">`, `<br>`, `<nobr>`. SmartFormat.
- Pluralizacja EN `{X:p:|s}` — polski ma 3 formy, składnia `:p:` daje 2. 6 wpisów UI
  przeredagowano na „rzeczownik: {liczba}" zamiast zależeć od pluralizatora.

## Eksport/import (sprawdzony)
- Eksport: UnityPy, odczyt `m_TableData` z EN bundla → JSON per tabela. `tools/export_strings.py`.
- Round-trip: klon EN bundla, podmiana `m_Localized` po `m_Id`, zmiana `m_Name` i `m_LocaleId`
  na pl-PL, `env.file.save()`. Weryfikacja ponownym odczytem — 5274 wpisy PL zgodne. Niezawodne.
- Walidacja placeholderów (liczba `{` `}` `<style>` `<br>` EN==PL) — 0 niezgodności na 5273.

## Integracja: POTWIERDZONA W GRZE (test przez klienta Steam, zrzuty F12)

Build/kompilacja: BepInEx 5.4.23.5 Mono, portable .NET SDK 8.0.426, netstandard2.1, 0 błędów.
API Unity.Localization 1.4.5: `LocalizationSettings.SelectedLocale/AvailableLocales` (static),
`ILocalesProvider.AddLocale`, `Locale.CreateLocale`, `StringTableEntry.get_Value/GetLocalizedString`,
`TableEntry.Table/KeyId`, `LocalizationTable.TableCollectionName`.

**KLUCZOWA LEKCJA — menu/UI NIE odświeża się przez runtime hook.** Harmony postfix na
`StringTableEntry.get_Value` oraz hook `LocalizedStringDatabase.GenerateLocalizedString` SĄ wołane
(log potwierdza podmiany, 0 missów), ale **widoczne etykiety menu/opcji już wyrenderowane nie
odświeżają się** — gra używa `LocalizeStringEvent`/`LocalizedString` z cache. Ustawienie
`SelectedLocale=pl-PL` w runtime też NIE odświeżyło UI. Efekt: teksty w logu podmieniane, ale
ekran dalej angielski.

**CO ZADZIAŁAŁO (potwierdzone zrzutem): patch bundla Addressables en-US.** Podmiana `m_Localized`
w bundlu `localization-string-tables-english(unitedstates)(en-us)` na PL (slot „English" pokazuje
polski). Gra czyta teksty z bundla przy ładowaniu — zero odświeżania potrzebne. **CRC z catalog.json
NIE jest egzekwowane** (Player.log bez błędów mimo zmiany rozmiaru bundla 166KB→483KB). To
najprostsza, najpewniejsza droga dla tej gry. Plugin BepInEx pozostał tylko dla fontu.
- PUŁAPKA `\n`: oryginał EN ma PRAWDZIWE znaki newline (0x0A), nie literalne `\\n`. Przy tłumaczeniu
  łatwo wpisać `\\n` (widoczne w surowym podglądzie) — wtedy gra pokazuje dosłowne „\n". Zamienić na
  prawdziwy newline. Dotknęło 16 wpisów.
- PUŁAPKA nazwy tabeli: „TacticMap Character" ma SPACJĘ w TableCollectionName (nie `_`).

## Fonty: POTWIERDZONE W GRZE — glify składane z glifów gry, nie z TTF

Changa/ChakraPetch/metal-slug SDF: statyczne atlasy (pop=0), Alpha8 (SDF w kanale ALPHA, nie RGB!),
pointSize 88, padding 9, renderMode 4169 (SDFAA). Brak 16 glifów PL (ąćęłńśźż ĄĆĘŁŃŚŹŻ), mają ó/Ó.
Brak osadzonego m_FontData, brak fallbacków.

**LEKCJA 1 — font fallback (NotoSans/dynamiczny) ZAWODZI wizualnie.** Dodanie
`TMP_FontAsset.CreateFontAsset` + `TMP_Settings.fallbackFontAssets` renderuje polskie znaki, ALE:
(a) inny krój odstaje od pikselowego fontu gry, (b) złe metryki → łamanie linii („Kolejność" dzieli
„ć" do nowej linii). Odrzucone przez użytkownika.

**LEKCJA 2 — font gry ≠ czysty Google Font.** Pobrany czysty ChakraPetch/Changa (OFL) ma INNY krój
niż font w grze (udowodnione pikselowo: 's' gry grubsze/kątowe vs 's' z TTF). Generowanie glifów
z zewnętrznego TTF dało węższe, obce litery. NIE zakładać, że nazwa fontu = publiczny krój.

**LEKCJA 3 — rozwiązanie: SKŁADANIE z glifów gry (zadziałało, potwierdzone zrzutem).**
Nowy polski glif = litera bazowa skopiowana PIKSEL W PIKSEL z atlasu gry (krój idealny) + diakrytyk.
Diakrytyk: akut (´) dla ć/ń/ś/ź/wielkich — WYCIĘTY z istniejącego 'ó'/'Ó' gry (czysty blok ink do
przerwy przed literą), wyśrodkowany nad literą, bY = bY(Ó)-bY(O) nad bazą (spójność z Ó). Kropka ż,
ogonek ą/ę, belka ł — dorysowane SDF (font nie miał wzoru). Metryki: advance/bearingX = DOKŁADNIE
jak litera bazowa (inaczej nachodzenie — ł miało W=21>adv=21 i rozjeżdżało „G ł ośność"; naprawa:
belka w obrysie 'l', W=7=jak 'l'). SDF: render hi-res → distance_transform_edt → EDGE+SLOPE*dist.
Tekstura zapisywana przez UnityPy (RGBA, dane w kanale A); po zapisie czytać `np.array(img)[...,3]`.
Atlas Bold lekko rośnie (1024→~1200) gdy wolne miejsce pofragmentowane — gra to przyjęła.

## Platformy / test
- **POTWIERDZONE W GRZE** (Steam, Proton, zrzuty F12): teksty PL w menu, opcjach, intro, rozgrywce;
  polskie znaki w kroju gry (menu główne, opcje). To build Windows przez Proton.
- Uruchamianie do testu: TYLKO przez klienta Steam (`steam -applaunch 1590760`). Bezpośredni Proton
  run `.exe` NIE startuje gry (Facepunch.Steamworks blokuje poza Steam). BepInEx log: `BepInEx/LogOutput.log`.
- Zrzuty gracza (do wglądu agenta bez GUI): `userdata/<id>/760/remote/<appid>/screenshots/*.jpg` (F12).
- Proton nie domyka procesu gry przez SIGTERM z CLI — restart po zmianie DLL/bundla robi użytkownik.
- Instalacja: podmiana 2 bundli w `StreamingAssets/aa/StandaloneWindows64/` (text + font, backup .orig)
  + nakładka BepInEx (plugin fontu/locale). Odwracalne przez przywrócenie .orig i usunięcie BepInEx/.

## Narzędzia
UnityPy 1.25.4, Pillow 12.3.0, fontTools 4.66.1 (wspólny venv). Do glifów SDF: numpy+scipy+freetype-py
w osobnym lokalnym venv projektu. .NET SDK 8.0.426 (portable). BepInEx 5.4.23.5 win/linux x64 (z toolboxu).

## Aktualizacja 2026-10-24 — padding SDF, kształty dodatków i RC2

Warunki nadal: Windows x64 przez Proton, nie Linux native. Poniższe rozróżnia
potwierdzoną naprawę kresek od nowej zaakceptowanej próbki, jeszcze bez testu runtime.

- Screen `20261022104114_1.jpg`: Ś w WYJŚCIE miało kreskę z lewej i pod spodem.
  PPtr menu → ChakraPetch SDF → fallback Regular, materiał Big Outline.
  Przy paddingu 9 nowe glify miały tylko około 5 px odstępu. W otoczeniu Ś
  znajdowały się fragmenty Ń/Ć/Ę. Był to **bleeding atlasu**, nie brak glifu
  ani dowód podmiany kroju na Noto. Oglądaj cały obszar próbkowania materiału.
- `repair_font_padding.py`: 16 dodatków PL × 4 fonty przeniesiono do osobnych
  komórek z marginesem 24 px, atlasy 1024×2048. Oryginalne piksele odtworzono
  z `.orig`, wnętrza nowych glifów i metryki zachowano. Wymiary materiałów zgodne.
  **Użytkownik potwierdził tę naprawę w grze**: „Jest bardzo dobrze!”.
  Nie uogólniać 24 px na wszystkie fonty TMP ani tego potwierdzenia na późniejsze zmiany.
- Małe etykiety opcji: Changa/Bold; nagłówki i przyciski: ChakraPetch/Bold+UpperCase.
  Poprzednie prostokątne stemple dodatków SDF miały ucięte gradienty i dawały
  zgrubienia ogonków/belek. `refine_pl_diacritics.py` zachowuje natywne pole bazy,
  dodaje pełne pole diakrytyku SS8 (distance_transform_edt, slope 12.75), łączy max.
  Akcent pochodzi z komponentu ó/Ó, kropka z oryginalnej interpunkcji.
- **Trzon mierz na I/l, nie na przekroju e/E/a.** Środkowy wiersz tych liter może
  obejmować całą poprzeczkę, zawyżając wagę ogonka Regular. Otwarty dłuższy łuk
  z dwóch krzywych dał proporcjonalne ąęĄĘ. Wąskie ł otrzymało belkę z kontrolowanym
  overhangiem w ramach advance; przy zmianie bbox odpowiednio zmień bearing/UV.
- Ostatnia uwaga użytkownika dotyczyła tylko ł Changa Bold (+10% belki) oraz ąęĄĘ
  w Changa/ChakraPetch Regular. `adjust_font_details.py` zmienia dokładnie 9 glifów;
  nieedytowane kształty, UV, metryki i pełne marginesy identyczne, 18/18 PL/font.
  Ponowny odczyt: 5 obiektów zmienionych, pozostałe 166 binarnie identyczne.
  `refine-v2b` zaakceptowane z próbek; **jego rendering w grze NIEPOTWIERDZONY**.
- Przesuwając wydłużony ogonek w pierwszym nowym rzędzie, chroń cały pierwotny
  obszar atlasu: dodatkowy dolny padding nie może wejść w stare piksele. Odrzucona
  próba v2 naruszała ten warunek; v2b przeszło porównanie pełnych oryginalnych atlasów.
- Wydanie **1.0.1-rc2** zachowuje sprawdzoną integrację en-US→PL i dotychczasową DLL
  BepInEx 5.4.23.5. Użytkownik wybiera English; AddLocalePL=false/ForcePolish=false.
  Kopiujący SH/BAT/PS1 z backupami/odinstalowaniem, 33 pliki, ZIP 43 983 336 B.
  Oceniona delta po rekompresji UnityFS miała <1% COPY i większy payload niż ZIP
  pełnego gotowego bundla; fallback opisano w dokumentacji. Nie jest to dowód
  niemożliwości każdej innej delty ani uzasadnienie pakowania zbędnych assetów gry.
- Testy: 14 głównych + 2 dodatkowe grupy OK; pełny ZIP na sztucznej grze, ponowienie,
  nieznany stan, cofnięcie bez payloadu, obce zmiany, symlinki, uszkodzone kopie,
  rollback po błędzie podmiany, zmieniona lista plików, kontrolowany Steam/Flatpak,
  blokada procesu. Pierwszy backup to stan zastany, nie zawsze czysty oryginał.
  **BAT/PS1 na Windows, rzeczywisty Deck/Flatpak i nowy font runtime NIE testowane.**
- Komendy autora: `python3 tools/build_release.py`; plugin osobno przez
  `tools/build_plugin.py --dotnet <lokalny SDK> --output <nowy katalog>` (offline,
  netstandard2.1, .NET 8.0.426, 0 błędów/ostrzeżeń). ZIP tylko dołącza gotową DLL.
  UnityPy 1.25.4 / Pillow 13.0.0 / numpy 2.5.4 / scipy 1.18.1 w venv projektu;
  wspólny venv nie był modyfikowany. Szczegóły i hashe: projektowe FONT/PAKOWANIE.

## Aktualizacja 2026-10-26 — osobny SpriteFont, review i RC3

Warunki: Unity 2022.3.62f2 Mono / Windows Steam build 20366170 przez Proton.
Wygląd SpriteFont v2 zaakceptowany przez użytkownika („Akceptuję”); nowe
fonty/animacja/teksty w grze nadal **NIEPOTWIERDZONE**. Instalacja plików nie jest
testem renderera. Szczegóły: projektowe FONT-SPRITE.md, REVIEW.md, PAKOWANIE.md.

- Brak Ś/Ć/Ż w ROZMIEŚĆ JEDNOSTKI / PORAŻKA nie dotyczy TMP. PPtr lokalizator →
  SpriteTextTransition → SpriteText/pooler → SpriteChar prowadzi do
  Leikir.Tools.GUI.SpriteFont w ui_assets_all.bundle. TURA GRACZA używa tego samego
  toru. Font ma 37 obrazków (!, cyfry, A–Z), brak 18 PL.
- IL GetSprite wykonuje Char.ToUpper: 9 wielkich mapowań pokrywa małe i wielkie.
  SpriteChar podaje wspólny Sprite do renderera i overlay; zachowanie tego toru
  chroni animację bez przepisywania komunikatów na TMP.
- Generator build_sprite_font_pl.py tworzy 25×35 zamiast 25×25 (+6 px góra,
  +4 dół), bez zmniejszania 37 baz. Anchors renderera −4/25 i 1+6/25 oraz
  pivot 16.5/35 zachowują bazę także przy animowanym skalowaniu. Pivot .5
  z samym przesunięciem kompensuje spoczynek, ale nie wszystkie skale.
- Dwa inne SpriteChar korzystają z oryginalnego fontu: nowy font izolowano dla
  prefabu przejść 4957869686981609023. ID nowego fontu 7700261000000000100;
  48 nowych obiektów, tylko 2 z 29314 starych zmienione (prefab i rect).
  Po świeżym odczycie bundla wszystkie obrazy i stare obiekty sprawdzone.
- Kolejność tur łamało się przed ć w wąskim przycisku (ChakraPetch Bold 20,
  wrapping on, auto-size off). Zaakceptowano krótszą Kolejkę tur; to osobny problem
  składu, nie brak glifu. Lokalny wołacz Majorze: natywny choose po Major,
  fallback pozostałych Leader.Title bez zmiany globalnych nazw stopni.
- SmartFormat z Unity.Localization uruchomiono poza Unity na .NET 8: 10 kombinacji
  stopni × F/M, zagnieżdżony fallback działa. Sprawdzono SmartFormatTag nowych
  formatterów. Nie dowodzi to obecności dostawcy Leader we wszystkich scenach.
- Review: 91 zalecanych + 28 zaakceptowanych wariantów F/M + etykieta/wołacz;
  121 operacji / 120 kluczy. 30 pozostałych propozycji odłożone, nie odrzucone.
  DialogStoryArc ma błędne przypisania sensu już w źródłowych zasobach; pięć
  przykładów to nie pełna rekonstrukcja. Nie „naprawiać” tego samymi końcówkami.
- JSON ma mieszane formatowanie: zmieniaj literały pól PL, nie cały układ.
  Replay zaakceptowanych zmian przypnij do stałego commita sprzed review,
  nie HEAD. Po instalacji UI porównuj z zachowaną kopią źródłową w projekcie,
  nie nowym aktywnym bundem. pl.json buduj z tych samych PL co en-US,
  z prawdziwymi nazwami kolekcji (spacja w TacticMap Character).
- RC3 zachowuje en-US/BepInEx i TMP v2b. 34 pliki: dodany ui bundle oraz zmienione
  text bundle/pl.json; 31 pozostałych identyczne z RC2. ZIP 46 176 600 B.
  16 grup instalatora oraz odczyt wszystkich 5273 tekstów i sprite'ów z ZIP OK.
  BAT/PS1 Windows i rzeczywisty Deck/Flatpak NIE testowane. Oryginalne UI zachowaj
  przed lokalną instalacją; instaluj z backupami, nie kopiuj samego GameFiles.
- Narzędzia: UnityPy 1.25.4/Pillow 13.0.0 w lokalnym work/py-sdf/bin/python;
  .NET SDK 8.0.426, kontrolny build pluginu offline 0 błędów/ostrzeżeń.
  Generator ZIP tylko dołącza sprawdzoną DLL, nie kompiluje jej.
