# Metal Slug Tactics — Unity 2022.3.62f2 / Mono, Windows x64 Steam (Proton) (2026-10-21; aktualizacja 2026-10-24)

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
