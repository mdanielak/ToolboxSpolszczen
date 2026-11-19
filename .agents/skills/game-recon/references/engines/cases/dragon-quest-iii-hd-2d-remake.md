# DRAGON QUEST III HD-2D Remake — Unreal Engine 4.27 (Pak v3 + AES-256 + DataTables)

Przypadek: [DRAGON QUEST III HD-2D Remake, Steam Win64, AppID 2701660, wersja 2024].
Praktyka i narzędzia przygotowane w ramach projektu spolszczenia w `DRAGON_QUEST_III_HD2D_Remake_PolishTranslation/`.

## 1. Silnik i architektura archiwów
- **Silnik:** Unreal Engine 4.27.2 (`DQIIIHD2DRemake.exe`, Win64).
- **Struktura archiwum:** Zwykły pakiet UE4 `Game-WindowsNoEditor.pak` (43 MB, 289 plików, Pak v3, kompresja Oodle, szyfrowanie AES-256).
- **Klucz AES-256:** `0x0ba864658594187b9c3bc889619bcc11c689b760d9c4641750b466e2d051066a`.
- **Mount point:** `../../../Game/Content/Nicola/`.
- **Narzędzie ekstrakcji i pakowania:** `repak` v0.2.3:
  - Wypakowanie: `repak unpack -k 0x0ba864658594187b9c3bc889619bcc11c689b760d9c4641750b466e2d051066a Game-WindowsNoEditor.pak cache/en/`
  - Pakowanie łatki: `repak pack --version V3 --mount-point ../../../Game/Content/Nicola/ staging/ package/Game-WindowsNoEditor_P.pak`

## 2. Architektura tekstów — Całość w DataTables (Brak Locres)
- **Brak plików `.locres`:** W odróżnieniu od większości gier UE, teksty nie znajdują się w plikach lokalizacyjnych `GameText.locres`.
- **Tabelaryczny system 116 tabel `DataTable` (`.uasset/.uexp`):**
  - Wszystkie dialogi, kwestie NPC, nazwy własne, ekwipunek, zaklęcia i opisy znajdują się w 116 tabelach w `Data/DataTable/` i `Data/DataTable/Text/en/`.
  - Łącznie **15 454 wiersze** tabel, co odpowiada **16 894 jednostkom tekstowym** (uwzględniając formy liczby w `GOP_Text_Noun_ENGLISH.json`).
- **Rekompozycja binarna:** Skrypt parsuje binarne pliki `.uasset/.uexp` na bazie szablonów z `cache/en/`, uaktualnia tablice `Exports` w `.uasset` (offsety i rozmiary serializacji w `.uexp`) i generuje w 100% kompatybilne z silnikiem pliki binarne.

## 3. Makra silnika i struktura dialogów (Krytyczna lekcja)
- **Prefiksy mówców `*: `:**
  - W oryginalnych dialogach linie wypowiadane przez NPC mają prefiks `*: `.
  - Usunięcie tego prefiksu (błąd zewnętrznych tłumaczy maszynowych) psuje renderowanie okna dialogowego, podział na linie oraz wcinanie tekstu w grze.
- **Dynamiczne makra płci i wielkości drużyny gracza:**
  - Silnik wspiera w dialogach wbudowane makra:
    - `<IfGender_HERO(forma_męska,forma_żeńska)>` — płeć wybranego na starcie bohatera.
    - `<IfGender_LEADER(...)>` — płeć aktualnego lidera drużyny.
    - `<IfGender_ACTOR(...)>` — płeć aktywnego towarzysza wykonującego czynność.
    - `<IfSolo(kwestia_solo,kwestia_drużynowa)>` — zależne od tego, czy gracz podróżuje sam, czy z drużyną.
  - Dzięki temu język polski nie musi stosować sztucznych, bezosobowych konstrukcji („Udało się pokonać wroga”), lecz naturalne formy fleksyjne: `<IfGender_HERO(Pokonałeś,Pokonałaś)> wroga!`.
- **Formy żeńskie handlarek i rzeczoznawczyń (`_F`):**
  - W tabelach `GOP_Text_Item.json` i `GOP_Text_Shop.json` występują dedykowane klucze z sufiksem `_F`, w których czasowniki 1. osoby l.poj. muszą mieć formę żeńską (*Zbadałam*, *Chciałabym*).

## 4. Architektura fontów i polskie znaki
- **Oryginalne fonty zachodnie posiadają pełne polskie znaki:**
  - Czcionki `PlantinMTPro-Semibold.ufont`, `PlantinMTPro-Bold.ufont`, `PlantinMTPro-SemiboldIt.ufont` oraz `AvenirNextW1G-Demi.ufont` posiadają fabrycznie 100% polskich znaków diakrytycznych (`ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ`).
  - Podmienianie ich na zewnętrzne fonty (np. Arial/Roboto z poprzednich amatorskich spolszczeń) jest błędem niszczącym estetykę stylizowanego jRPG HD-2D.
- **Fonty pomocnicze (japońskie CFF/OTF):**
  - Czcionki `FOT-SkipPro-B.ufont`, `FOT-HummingStd-B/D.ufont`, `TT_RodinNTLG-B/DB.ufont` zostały zaktualizowane o brakujące polskie glify przy pomocy `OgonekFix` z użyciem `skia-pathops` (pełna boolean unia konturów bez artefaktów nakładania krzywych).
- **Rejestracja kultury `pl` w CompositeFont:**
  - W plikach `UI/Font/*_Font.uexp` należy dopisać kulturę `pl` do tablicy `Cultures` (`en;fr;it;de;pl;es;es-419`).

## 5. Dystrybucja i instalacja
- **Paczka modyfikacyjna:** Pojedynczy plik `Game-WindowsNoEditor_P.pak` (43.9 MB).
- **Instalacja:** Skopiowanie do folderu `Game/Content/Paks/` w katalogu gry.
- **Czystość instalacji:** Zero podmiany plików wykonywalnych, pełna kompatybilność ze Steam Deck / Linux Proton oraz Windows.
