# Monster Train — Unity 2019.4 / Mono, I2 Localization + Ink, MT Rail Display PL + Caveat

Studio / seria: Shiny Shoe / Good Shepherd, seria Monster Train (część 1; część 2: `monster-train-2.md`).
Silnik: Unity 2019.4.4f1, MonoBleedingEdge, Windows x64 (Steam 1102190), Linux przez Proton; Addressables.
Tekst: I2.Loc (`resources.assets`: obiekt 135 `I2Languages` 6864 wpisy, 136 `I2LanguagesInk` 346 wpisów).
Fonty: TextMeshPro, `MT Rail Display PL` (Acme rozszerzony o 18 znaków PL, OFL 1.1) + Caveat Regular. Glosariusz: `../../../../glossary/references/monster-train.md`.
Źródło: projekt `MonsterTrain_PolishTranslation` (`ANALIZA.md`, `EKSTRAKCJA.md`, `FONT.md`, `REVIEW.md`, `PAKOWANIE.md`), 2026-11-02.
Stan: 0.1.0-rc2 ukończone — komplet 7210 wpisów przetłumaczony, zrecenzowany w 2 rundach (159 poprawek) i zintegrowany; paczka ZIP 158.8 MB; instalator przetestowany na kopiach; test gry runtime NIEPOTWIERDZONE.

## Przeniesione z Monster Train 2
- Projekt świadomie wzorowany na MT2: kodek I2, slot `Polish/pl`, nazewnictwo i glosariusz
  (Pyre → Stos, Ember → Żar, run → wyprawa, Pyre Heart → Serce Stosu, Spine Chief → Grzbietoczłek, Seraph the Chaste → Seraf Czysty).
- Schemat `TermData` w 2019.4 taki sam jak w MT2; kodek `tools/i2_codec.py` daje bajtowy round-trip.

## Tekst i przegląd (review)
- Eksport do `translation/en/main.tsv` i `ink.tsv` (kolumny key/text/context/kind), razem 7210 wpisów.
- Przetłumaczono 100% wierszy sekwencyjnie modelem Gemini Flash.
- Przegląd `reviewer`: Runda 1 (133 poprawki) + Runda 2 (26 poprawek nałożonych, w tym naprawa dialogów Bóstwa InkLoc-0354/0358, DLC „Ostatnie Bóstwo”, Tory, Bezskrzydli, Piekłorodni, metafora szyn). Walidacja: 0 błędów tagów.

## Fonty
- Wszystkie łacińskie TMP statyczne (`m_AtlasPopulationMode = 0`), bez źródła TTF; z 18 liter PL tylko ó/Ó.
- Poprawka: osadzenie wektorowego fontu `MT Rail Display PL` (pochodna Acme-Regular z kompletem 18/18 polskich znaków, SIL OFL 1.1), `Caveat Regular` (dla dziennika) oraz `RussoOne-Regular`.
- Wektorowe glify i dynamic inline Alpha8 atlasy w `sharedassets0.assets` oraz w bundle Addressables (`duplicateassetisolation...bundle`).
- Zaktualizowano metadane `catalog.json` (`m_Crc = 0`, nowy hash MD5). Podgląd `docs/font-trial.png` zatwierdzony.

## Pakowanie i instalator
- Copy-installer (`templates/copy-installer/`): paczka ZIP `MonsterTrain_PL_0.1.0-rc2.zip` (158.8 MB).
- 4 pliki payloadu: `resources.assets`, `sharedassets0.assets`, `catalog.json`, `duplicateassetisolation...bundle`.
- Licencje fontów w `Licencje/`, instrukcja w `CZYTAJ_MNIE.txt`.
- Zautomatyzowane testy instalatora na kopii ze spacjami i polskimi znakami (`work/test-install/`): świeża instalacja, re-instalacja, kontrola wersji (`MonsterTrain.exe`, reakcje na n i t), pełne odinstalowanie z przywróceniem sum kontrolnych — wszystkie testy zaliczone 100%.

## Pułapki
- Typetree `LanguageSourceAsset` w UnityPy okrojony (błąd po 44 B nagłówka) — niezbędny własny parser/koder binarny.
