# Slender Threads — Unity, fonty źródłowe TMP (2026-10-17)

## Build i zakres dowodów
- Blyts, Steam AppID 1116480, BuildID 20800024, depot 1116483 / manifest 5440362741390304000; Unity 6000.0.59f2, Mono, natywny Linux x86_64.
- EN zastąpiono polskim w istniejącym slocie, dubbing pozostał EN. RC2 zainstalowano lokalnie; użytkownik po wcześniejszym RC1 powiedział „Bardzo dobrze to wygląda”, nie wskazał ekranów ani zakresu rozgrywki. **Fonty/SDF w poszczególnych scenach i pełny runtime: NIEPOTWIERDZONE.**
- Dowody i komendy szczegółowe: `docs/FONT.md`, `docs/EKSTRAKCJA.md`, `docs/ENGINE-CASE.md`, `docs/REVIEW.md` i `docs/PAKOWANIE.md` repo projektu. Nie przenosić identyfikatorów obiektów ani offsetów na inny build.

## Tekst, eksport i integracja
- Statyczny IL loadera: domyślne EN czyta bezpośrednio Yarn z `StreamingAssets/Dialogues`; tłumaczenia CSV służą innym językom, `dialogues_en.csv` nie jest źródłem tego slotu.
- Eksport 114 natywnych plików: 107 Yarn / 1736 węzłów, 819 wpisów JSON, trzy TXT i hints / 165 niepustych wierszy. Węzeł nie oznacza jednej kwestii.
- `python3 tools/localization.py export` zapisuje osobno `translation/en` i `translation/pl`, odmawia nadpisania; `validate` sprawdza 114 plików, SHA EN, strukturę Yarn, placeholdery i tagi; `build` integruje kopie do `work/integrated`.
- Po instalacji RC1 katalog gry zawierał już PL. `validate|build --source-streaming-assets ../.slender-threads-pl/base/SlenderThreads_Data/StreamingAssets` sprawdzono względem pierwszych backupów i manifestu źródeł; nie uznawać zainstalowanego PL za oryginał.
- Review: 5327 wpisów (5228 różnych EN/PL + 99 identycznych ocenionych osobno), 23 poprawki zaakceptowane. RC2 zmieniło tylko 19 plików tekstowych z 142 zasobów payloadu; 27 assets i DLL identyczne z RC1. Statyczny IL rozróżnił `Version ` w menu od diagnostycznych literałów.

## Pułapka schematów i diagnoza fontów
- Okrojony typetree `MonoBehaviour` dawał wiarygodnie wyglądający nagłówek, lecz nie całość. Schematy z TypeTreeGeneratorAPI 0.0.10 wymagały `align4` po bazowym `m_Enabled`: bez tego round-trip bajtowy mógł przejść, ale PPtr skryptu był błędny. Porównano niezależnie oryginalny nagłówek i surowe bajty.
- Trzy struktury Spine pozostały niepełne; nie zapisano ich. Ścieżki etykieta → TMP_FontAsset → m_SourceFontFile ustalono dla menu/dialogów, podpowiedzi i dzienników, nie na podstawie samej nazwy kroju.
- Eczar (menu/dialogi), Kalam (dziennik pułkownika) i Special Elite miały 18/18 polskich liter w źródłach; zapisane tablice atlasu TMP zawierały tylko część, fonty są Dynamic/MultiAtlas. Pełny TTF **nie dowodzi** wyrenderowania nowych znaków.
- Rock Salt (podpowiedzi, `sharedassets5.assets` Font/49 → TMP/177) i Walter Turncoat (dziennik Oswalda, `sharedassets20.assets` Font/9 → TMP/25) miały tylko 4/18 polskich liter w osadzonych TTF. Fallback nie był potwierdzoną naprawą zgodną z krojem.
- `tools/font_patch.py` złożył 14 brakujących glifów każdego fontu z jego własnych konturów/akcentów (w tym osobno kotwiczony ogonek). Pochodne ST Notes PL / ST Diary PL z zachowaniem copyrightu i licencji Apache 2.0.
- Nowe glify dopisano na końcu: stary glyph order, kontury, cmap, metryki i **168 dawnych mapowań TMP→glyph** zweryfikowano po zapisie. Bez wymiany fontu, resetu atlasu, zmiany materiału czy przełączenia istniejącego Dynamic/MultiAtlas.
- W dwóch kopiach `.assets` zmienił się tylko `m_FontData` po jednym obiekcie Font; pola/fonty TMP i inne obiekty pozostały bez zmian. Wynik ponownie otwarto przez nowy `UnityPy.load`, nie przez ten sam ObjectReader.
- Podgląd Pillow z **ponownie odczytanych osadzonych TTF** ma wszystkie 18 znaków PL, przejrzany i zaakceptowany offline przez użytkownika. To nie screenshot Unity: generowanie SDF, fallback, clipping, łamanie napisów i zajętość atlasu w runtime nadal **NIEPOTWIERDZONE**.

## Pozostała integracja, wydanie i ograniczenia
- `tools/import_graphics.py` zachował format/mipmapy i alfa poza jawnymi regionami; zbiorcze `tools/verify_integration.py` sprawdziło 112 wystąpień tekstur i oba Font w 27 assets na świeżo otwartych kopiach. W RC2 bez ponownego importu binariów, porównano je bajtowo z RC1.
- Kasyno CASINO pozostawiono po decyzji użytkownika: sześć siatek 3D liter, sam retusz tekstury mógłby przyciąć zamiennik. Krzyżówka, niejednoznaczne symbole i nieczytelny druk także jawnie wyłączone.
- Generator kopiujący i natywny instalator Linux: 142 jawne pliki, zachowanie pierwszych backupów; RC2 ZIP CRC oraz 23/23 scenariusze na sztucznych drzewach. Instalacja RC2: 142/142 wyników i 142/142 pierwszych backupów zweryfikowane; brak testu gry, Windows/Proton i rzeczywistego Steam Deck.
- Środowisko: wspólny Python 3.12.3, UnityPy 1.25.4, fontTools 4.66.1, Pillow 12.3.0; osobny venv projektu TypeTreeGeneratorAPI 0.0.10, dnfile 0.18.0, dncil 1.0.2, pefile 2024.8.26. Nie mieszać przez PYTHONPATH; nie przenosić venv do paczki gracza.
