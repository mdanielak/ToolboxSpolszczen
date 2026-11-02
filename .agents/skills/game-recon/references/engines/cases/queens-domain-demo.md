# Queen's Domain Demo — Unreal Engine 4 (Pak v11, Locres v3, CFF OTF)

Przypadek: [Queen's Domain Demo, Steam Win64, AppID 4081520 / 1799840, wersja 2026].
Praktyka i narzędzia przygotowane w ramach 100% zrealizowanego spolszczenia.

## 1. Silnik i struktura archiwów
- **Silnik:** Unreal Engine 4 (`UE4`, Win64).
- **Struktura archiwum:** `QueensDomain/Content/Paks/QueensDomain-WindowsNoEditor.pak` (593 MB, format Pak v11, `MountPoint: ../../../`, 19 476 wpisów).
- **Kompresja i szyfrowanie:** Wszystkie zasoby w archiwum są **nieskompresowane (`comp_method = 0`)** i **nieszyfrowane**, co pozwala na błyskawiczny odczyt i budowę pakietów za pomocą czystego Pythona bez biblioteki Oodle. Brak kontenerów IoStore (`.ucas`/`.utoc`).

## 2. Rurociąg tekstów gracza
- Wszystkie teksty gry (UI, ekwipunek, bronie, opisy, statystyki, dialogi NPC, questy z jajami Rybiej Żony, menu) są w 100% scentralizowane w:
  - `QueensDomain/Content/Localization/Game/en/Game.locres` (wersja 3 Compact, 1522 wpisy, w tym 344 celowe wpisy `<Empty String>`).
- Przestrzenie nazw: `ImportedStringTable` (1414 wpisów), `Dialogue` (88 wpisów), `StatusScreen` (1 wpis), `""` (19 wpisów).
- Brak hardcodowanych tekstów w `QueensDomain-Win64-Shipping.exe`. Dialogowe assety `.uasset` odwołują się kluczami do przestrzeni `Dialogue` w `Game.locres`.

## 3. Fonty i obsługa polskich znaków
- **Główny font:** `QueensDomain/Content/UI/Fonts/Codec-Pro-News.ufont` (214 KB).
- **Format:** CFF OpenType (`OTTO`), krój *Codec Pro News* autorstwa Zetafonts.
- **Glify PL:** Font posiada **100% fabryczną obsługę wszystkich 18 polskich znaków** (`0x0104`–`0x017C`).
- Nie wymaga żadnej modyfikacji binarnej ani podmiany glifów. Silnik UE4 renderuje go wektorowo w runtime przez subsystem Slate / FreeType.

## 4. Pułapki narzędziowe
- **Placeholder `<Empty String>`:** W string table UE4 wpisy bez tekstu mają wartość `<Empty String>`. Standardowy walidator tagów XML (`review_tools.py`) traktował `<Empty String>` jako niedomknięty tag `<Empty>`. Rozwiązanie: dodanie `'Empty'` do zbioru `VOID_TAGS` w adapterze walidatora.

## 5. Dystrybucja i instalacja
- Spolszczenie dystrybuowane jest jako pojedynczy plik łatki:
  - `QueensDomain/Content/Paks/QueensDomain-WindowsNoEditor_P.pak` (ok. 150 KB).
- Silnik UE4 automatycznie montuje archiwum `_P.pak` z wyższym priorytetem, natychmiastowo podmieniając `Game.locres`.
- Zero ingerencji w pliki oryginalne gry.

## 6. Status testów
- Test w działającej grze: **NIEPOTWIERDZONE** (zweryfikowano offline: roundtrip Locres, walidacja placeholderów, struktura Pak v11 zgodna z formatem wejściowym). Ryzyka do sprawdzenia w grze: czy silnik montuje `_P.pak` bez podpisu/hash index, czy kultura gry odczytuje ścieżkę `Localization/Game/en`, czy dłuższe PL mieszczą się w UI.

## Aktualizacja 2026-10-31 — KOREKTA sekcji 3 i 6 (fonty)
Źródło: lokalne `docs/ENGINE-CASE.md` projektu (Steam demo 1.0.3, UE 4.27).
- **Sekcja 3 jest błędna:** Codec Pro News ma PL, ale **nie jest fontem menu i dialogów**.
  `GameMenu`/`SaveMenu` → `DefaultTextStyle` → composite `Rockwell.uasset`; `DialogueScreen` →
  `DialogueRichText` → ten sam composite. Trzy odmiany Rockwell `.ufont` (OpenType/CFF, 254 wpisy cmap)
  miały tylko Łł Óó — brak 14 liter. Zrzuty z gry (27.10) pokazały romby ze znakiem zapytania.
- Lekcja: sprawdzaj font **faktycznie wskazany przez styl tekstu** (TextStyle → composite font → `.ufont`),
  nie pierwszy znaleziony `.ufont`. Romb z `?` nie dowodzi złego kodowania — locres miał poprawne litery.
- Poprawka: `tools/build_polish_rockwell.py` (fontTools 4.65.0) składa glify z obrysów liter bazowych
  i akcentów tego kroju, uzupełnia cmap i klasy GPOS, zachowuje metryki; osobny pak fontów obok paku
  tekstu (wydanie 1.1-rc1). Wygląd w grze NIEPOTWIERDZONY (akceptacja na podglądzie FreeType).
- Status testów (sekcja 6): tekstowy pak został załadowany przez grę (polskie menu na zrzutach).
- Instalator: Windows PowerShell 5.1 nie znalazł `Get-FileHash` — to błąd szablonu toolboxa przy starcie
  z PowerShell 7 (dziedziczony `PSModulePath`), naprawiony w szablonie 2026-11-02.
