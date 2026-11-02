# Monster Train — Unity 2019.4 / Mono, I2 Localization + Ink, TMP statyczny (w toku)

Studio / seria: Shiny Shoe / Good Shepherd, seria Monster Train (część 1; część 2: `monster-train-2.md`).
Silnik: Unity 2019.4.4f1, MonoBleedingEdge, Windows x64 (Steam 1102190), Linux przez Proton; Addressables.
Tekst: I2.Loc (`resources.assets`: obiekt 135 `I2Languages` 6864 wpisy, 136 `I2LanguagesInk` 346 wpisów).
Fonty: TextMeshPro, atlasy statyczne. Glosariusz: `../../../../glossary/references/monster-train.md`.
Źródło: projekt `MonsterTrain_PolishTranslation` (`ANALIZA.md`, `EKSTRAKCJA.md`, `FONT.md`), 2026-11-02.
Stan: przekład i font w toku — wydanie i runtime NIEPOTWIERDZONE.

## Przeniesione z Monster Train 2
- Projekt świadomie wzorowany na MT2: kodek I2, slot `Polish/pl`, nazewnictwo i glosariusz
  (Pyre → Stos, Ember → Żar, run → wyprawa, Pyre Heart → Serce Stosu).
- Schemat `TermData` w 2019.4 taki sam jak w MT2; kodek `tools/i2_codec.py` daje bajtowy round-trip.

## Tekst
- Eksport do `translation/en/main.tsv` i `ink.tsv` (kolumny key/text/context/kind), razem 7210 wpisów.
- Zachowuj `<style=…>`, `<color=…>`, tokeny `[…]`, `{…}` i `[i2p_…]`.

## Fonty — różnica względem MT2
- Wszystkie łacińskie TMP statyczne (`m_AtlasPopulationMode = 0`), bez źródła TTF; z 18 liter PL
  tylko ó/Ó. RussoOne (RU) 0/18.
- Atlasy już inline (Alpha8, `m_IsReadable=True`, `m_StreamData` puste) — ryzyko crasha z MT2
  (strumieniowane atlasy) tu nie występuje.
- Próba: osadzenie 7 obiektów `Font` (PT Sans Narrow, Roboto, uzupełniony Acme → „MT Rail Display PL”,
  SIL OFL z Reserved Font Name) i przełączenie TMP na dynamiczne — przygotowane na kopii
  (`work/font-trial/`), akceptacja wyglądu i test w grze jeszcze nie zapisane.

## Pułapki
- Typetree `LanguageSourceAsset` w UnityPy okrojony (błąd po 44 B nagłówka) — potrzebny własny kodek.
