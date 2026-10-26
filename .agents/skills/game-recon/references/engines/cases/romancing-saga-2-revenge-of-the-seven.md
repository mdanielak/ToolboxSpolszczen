# Romancing SaGa 2: Revenge of the Seven — Unreal Engine 4.27 (IoStore + Pak v11)

Przypadek: [Romancing SaGa 2: Revenge of the Seven, Steam Win64, AppID 2455640, wersja 2024].
Praktyka i narzędzia przygotowane w ramach 100% zrealizowanego i potwierdzonego w grze spolszczenia.

## 1. Silnik i hybrydowa architektura archiwów
- **Silnik:** Unreal Engine 4.27.2 (`RS2re_Engine_Xeen`, Win64).
- **Struktura archiwów:** Hybrydowa — nieszyfrowany pakiet `Game-WindowsNoEditor.pak` (136.5 MB, Pak v11, kompresja Oodle) obok kontenera IoStore `Game-WindowsNoEditor.ucas` (~17 GB) i `.utoc` (~13 MB).

## 2. Podwójny rurociąg tekstów w UE4.27 (Krytyczna lekcja)
- **Teksty UI, menu, opisy, ekwipunek i almanach:**
  - Odczytywane z `Game/Content/Localization/GameText/<CULTURE>/GameText.locres` (v3).
  - Wymóg `SourceStringHash`: Silnik weryfikuje `HashString(*InSourceString) == Entry->SourceStringHash`. Ustawienie hasha na `0` (jako wildcard) **psuje menu**, powodując wyświetlanie surowych identyfikatorów (`menuitem_mn_continue`). Autentyczne hashe z metadanych muszą zostać zachowane.
  - Wymóg przestrzeni nazw: Wszystkie klucze muszą należeć do przestrzeni `LD_GameText`.
- **Filmy przerywnikowe (LevelSequence/Bink) oraz popupy samouczków:**
  - Silnik **NIE** czyta ich z `GameText.locres`. Pobiera je w runtime bezpośrednio z tabeli `DataTable` `/Game/Main/Text/Data/<CULTURE>/DT_TextTable_<CULTURE>.uasset` wewnątrz kontenera IoStore (`.ucas`/`.utoc`).
  - Podmiana wyłącznie pliku `.pak` pozostawia filmy i samouczki w języku angielskim.
  - **Rozwiązanie IoStore:** Skrypt parsuje binarny `.uasset` tabeli (18 860 wierszy), podmienia wiersze na polskie z zachowaniem branchy wieloliniowych i generuje natywny kontener łatek: `Game-WindowsNoEditor_P.utoc` i `Game-WindowsNoEditor_P.ucas` (oraz redundantnie wewnątrz `_P.pak`).

## 3. Fonty i obsługa polskich znaków
- **Format:** 4 pliki TrueType w nagłówku `.ufont` w `Game/Content/UI/Font/en-US/` (`SE-MLSDI`, `SE-MLSDK`, `SE-MLSEQ`, `SE-MLSER`).
- **Brakujące znaki:** W oryginale tylko Latin-1 (posiadały `ó/Ó`, brakowało 16 znaków: `ąćęłńśźż ĄĆĘŁŃŚŹŻ`).
- **Rozwiązanie:** Narzędzie `fonttools` dorysowało kontury brakujących glifów bazując na istniejących znakach i znakach diakrytycznych, rozszerzając subtablicę `cmap` format 4 do 252 glifów.

## 4. Pułapki UI i stałe szerokości kontrolek
- **Zakładki w walce:** Pasek poleceń walki ma stałą szerokość slotów (~100 px). Tłumaczenie `menuitem_mn_consumable` jako *Przedmioty* (10 znaków) nakładało się na *Atak łączony*. Skrócenie do *Zapasy* (6 znaków) całkowicie usunęło kolizję.
- **Przycisk ucieczki (`[Z]`):** Kontrolka `Flee` obok ikony `[Z]` jest wyśrodkowana. Wyraz *Ucieczka* (8 znaków, 132 px) wchodził w lewo o 14 px pod żółtą ikonę klawisza `[Z]`. Zastąpienie przez militarny termin **Odwrót** (6 znaków, zgodny z okrzykami postaci w bitwie) rozwiązało problem nakładania się.

## 5. Dystrybucja i instalacja
- Kompletna łata składa się z 3 plików umieszczanych w `Game/Content/Paks/`:
  - `Game-WindowsNoEditor_P.pak` (45 MB)
  - `Game-WindowsNoEditor_P.utoc` (1.2 KB)
  - `Game-WindowsNoEditor_P.ucas` (12.3 MB)
- Brak jakichkolwiek modyfikacji oryginalnych plików gry ani plików wykonywalnych. 100% zgodność ze Steam Deck (Proton) i Windows.
