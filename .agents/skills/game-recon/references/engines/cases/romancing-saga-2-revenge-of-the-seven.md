# Romancing SaGa 2: Revenge of the Seven — Unreal Engine 4.27 (IoStore + Pak v11)

Przypadek: [Romancing SaGa 2: Revenge of the Seven, Steam Win64, AppID 2455640, wersja 2024; wydanie PL 1.0, 9 rund review (1 463 poprawki, decyzje D-1…D-24), gra ✔].
Praktyka i narzędzia przygotowane w ramach 100% zrealizowanego i potwierdzonego w grze spolszczenia (17 915 kluczy, 2 378 nazw własnych z `glossary_names.tsv`).

## 1. Silnik i hybrydowa architektura archiwów
- **Silnik:** Unreal Engine 4.27.2 (`RS2re_Engine_Xeen`, Win64 / Steam + Proton).
- **Struktura archiwów:** Hybrydowa — nieszyfrowany pakiet `Game-WindowsNoEditor.pak` (136.5 MB, Pak v11, kompresja Oodle) obok kontenera IoStore `Game-WindowsNoEditor.ucas` (~17 GB) i `.utoc` (~13 MB).
- **Dekompresja Oodle na Windows i Linuksie:** W `tools/locres_tool.py` i `tools/iostore_tool.py` `load_oodle()` obsługuje zarówno `oo2core_8_win64.dll` (`ctypes.WinDLL` na Windows), jak i `liboo2corelinux64.so.9` (`ctypes.CDLL` na Linuksie), co umożliwia pełną ekstrakcję i budowę paczki również pod Linuksem.

## 2. Podwójny rurociąg tekstów w UE4.27 (Krytyczna lekcja)
- **Teksty UI, menu, opisy, ekwipunek i almanach:**
  - Odczytywane z `Game/Content/Localization/GameText/<CULTURE>/GameText.locres` (v3 Compact, 10 kultur).
  - Wymóg `SourceStringHash`: Silnik weryfikuje `HashString(*InSourceString) == Entry->SourceStringHash`. Ustawienie hasha na `0` (jako wildcard) **psuje menu**, powodując wyświetlanie surowych identyfikatorów (`menuitem_mn_continue`). Autentyczne hashe z metadanych muszą zostać zachowane.
  - Wymóg przestrzeni nazw: Wszystkie klucze muszą należeć do jednej przestrzeni `LD_GameText` (17 915 kluczy, 14 349 unikalnych tekstów).
- **Okna modalne Slate:** `Engine/Content/Localization/Engine/<kultura>/Engine.locres` (5 kultur: `Yes` / `No` / `Cancel` → `Tak` / `Nie` / `Anuluj`).
- **Filmy przerywnikowe (LevelSequence/Bink) oraz popupy samouczków:**
  - Silnik **NIE** czyta ich z `GameText.locres`. Pobiera je w runtime bezpośrednio z tabeli `DataTable` `/Game/Main/Text/Data/<KULTURA>/DT_TextTable_<KULTURA>.uasset` wewnątrz kontenera IoStore (`.ucas`/`.utoc`).
  - Podmiana wyłącznie pliku `.pak` pozostawia filmy i samouczki w języku angielskim.
  - **Rozwiązanie IoStore:** Skrypt `tools/iostore_tool.py` parsuje binarny `.uasset` tabeli (`EN-US` i `ja-JP`, 18 860 wierszy, z czego 17 915 podmienionych), zachowuje branche wieloliniowe i generuje natywny kontener łatek: `Game-WindowsNoEditor_P.utoc` i `Game-WindowsNoEditor_P.ucas` (oraz redundantnie wewnątrz `_P.pak`).

## 3. Fonty i obsługa polskich znaków
- **Format:** 4 pliki TrueType w nagłówku `.ufont` w `Game/Content/UI/Font/en-US/` (`SE-MLSDI`, `SE-MLSDK`, `SE-MLSEQ`, `SE-MLSER`).
- **Brakujące znaki:** W oryginale tylko Latin-1 (posiadały `ó/Ó`, brakowało 16 znaków: `ąćęłńśźż ĄĆĘŁŃŚŹŻ`).
- **Rozwiązanie:** Narzędzie `tools/patch_fonts.py` (`fonttools`) dorysowało kontury brakujących glifów bazując na istniejących znakach i diakrytach, rozszerzając subtablicę `cmap` format 4 do 252 glifów.

## 4. Pułapki UI, stałe szerokości kontrolek i review (D-1…D-24 + Partia 9)
- **Zakładki w walce i menu głównym:** Pasek poleceń walki ma stałą szerokość slotów (~100 px). Tłumaczenie `menuitem_mn_consumable` jako *Przedmioty* (10 znaków) nakładało się na *Atak łączony*. Skrócenie do **Zapasy** (6 znaków) usunęło kolizję. Analogicznie w menu głównym `Inventory` zmieniono na **Zapasy** (D-5), usuwając duplikat z sąsiednim `Equipment` (*Ekwipunek*).
- **Przycisk ucieczki (`[Z]`):** Kontrolka `Flee` obok ikony `[Z]` jest wyśrodkowana; *Ucieczka* (8 znaków, 132 px) wchodziła pod ikonę. Zastąpienie przez **Odwrót** (6 znaków, spójne z okrzykami bitewnymi) rozwiązało nakładanie się.
- **Spójność nazewnicza i płeć postaci:** W pytaniach egzaminacyjnych Uniwersytetu (`question_mn_*`) oraz opisach ksiąg zaklęć i zadań nazwy muszą dokładnie odpowiadać `propername_mn_*`; przy klasach takich jak Kowal Cesarski (`imperialsmith` — Frosti) należy pilnować rodzaju żeńskiego z karty postaci.

## 5. Dystrybucja, kolejność budowy i instalacja
- **Kolejność budowy (ważna):** `iostore_tool.py build` → `locres_tool.py build-pak` → `build_zip.py` (odwrotna kolejność pakuje do `.pak` nieaktualny `.uasset`).
- Kompletna łata składa się z 3 plików umieszczanych w `Game/Content/Paks/`:
  - `Game-WindowsNoEditor_P.pak` (45.1 MB, 21 plików)
  - `Game-WindowsNoEditor_P.utoc` (1.2 KB)
  - `Game-WindowsNoEditor_P.ucas` (12.3 MB)
- Brak modyfikacji oryginalnych plików gry ani EXE. Zgodność z Windows i Steam Deck (Proton).
