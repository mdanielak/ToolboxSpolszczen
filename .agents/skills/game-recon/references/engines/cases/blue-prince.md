# Blue Prince — Unity 6000.0 / IL2CPP, XUnity.AutoTranslator, TMP statyczny SDF

Studio / seria: Dogubomb / Raw Fury.
Silnik: Unity 6000.0.58f2, IL2CPP (metadata v31), Windows x64, Addressables (`catalog.bin`).
Tekst: TMP w scenach/bundle (21 933 pola, ~4920 unikalnych) → słownik XUnity.AutoTranslator.
Fonty: TMP SDF statyczne (LiberationSans, Charcuterie Block). Glosariusz: `../../../../glossary/references/blue-prince.md`.
Źródło: projekt `BluePrince_PolishTranslation` (`ANALIZA.md`, `docs/FONT.md`, `PAKOWANIE.md`, `POSTEP.md`), 2026-10-19 … 11-02.
Stan: tekst ukończony (20 099 wpisów), fonty zaakceptowane, grafiki i paczka w toku; runtime NIEPOTWIERDZONE.

## Metoda — wzór z nieoficjalnej paczki włoskiej
- Istniejąca paczka IT: BepInEx 6 IL2CPP (CoreCLR `dotnet/`, Doorstop `winhttp.dll`) + XUnity.AutoTranslator
  i ResourceRedirector; słownik `BepInEx/Translation/<lang>/Text/BluePrince.txt` (`EN=PL`, ~20 100 wierszy).
- PL: ten sam runtime (BepInEx 6.0.0-be.755, Doorstop 4.5.0, XUnity 5.6.1), `Language=pl`,
  słownik generowany `tools/export_xunity.py` z `translation/pl/pl-dict.tsv` (id, en_sha1, pl).
- Pułapki słownika XUnity: separator to pierwszy `=` niepoprzedzony nieparzystą liczbą `\`;
  14 powtórzonych kluczy (8 z różnymi wartościami); 28 reguł `r:`/`sr:`; wiersze `#ERROR!` to wpisy,
  nie dyrektywy. `Endpoint=` pusty wyłącza tłumaczenie maszynowe; nie kopiuj `DisableCertificateValidation=True`.
- Generator interop BepInEx może przy pierwszym starcie pobierać biblioteki — nie deklaruj pracy offline bez testu.

## Fonty
- Statyczne atlasy TMP w `sharedassets0/1/2.assets` — sam plugin XUnity nie doda glifów bez własnego
  AssetBundle TMP (brak Unity Editor), więc glify PL idą jako podmienione assety + instalator kopiujący.
- LiberationSans SDF odbudowany z **natywnego TTF dołączonego do gry** (obiekt Font) — 16 glifów PL
  z konturów źródłowych zamiast składania z akcentów. Wygląd zaakceptowany 2026-11-02.
- Charcuterie Block (komercyjny krój) bez zmian; numery glifów źródła ≠ TMP — nie da się po prostu
  włączyć Dynamic bez mapowania. Spacja źródła szersza o ~1,84 px przy rozmiarze 43.

## Grafiki
- 566 obrazów + 88 zagadek z tekstem do przerobienia osobnym etapem (assety, nie XUnity).
