# TOEM — Unity 2019.4.41f1 / IL2CPP, Linux natywny x86_64 Steam (2026-10-22)

## Aktualizacja 2026-10-24 — RC6 Windows/Proton potwierdzone przez użytkownika

Aktualny wynik: TOEM_PL_Proton_RC6.zip, copy-installer dla Windows x64/Proton,
nie plugin BepInEx. Użytkownik zgłosił „dziala!” po RC6 w kontekście Deck/Proton.
Nie jest to pełne przejście wszystkich scen ani test PS1 na natywnym Windows.
Niżej zachowano historyczne próby z 2026-10-22; nie przenosić ich statusu na RC6.

- Silnik nadal Unity 2019.4.41f1 / IL2CPP, AppID 1307580; Windows markery:
  TOEM.exe, GameAssembly.dll; resources.assets target_platform=19, 239 obiektów.
- I2 path_id=197: 3438 termów / 12 języków; istniejące 3390 PL w slocie 11,
  gracz wybiera Turkish. Round-trip Windows identyczny bajtowo, pełne EN i klucze
  zgodne z wcześniejszą referencją. Nie tłumaczono ponownie.
- Uwaga na EN.tsv: historyczny eksport zawiera niecytowane nowe linie. splitlines
  nie daje rekordu na term; kontrola importu korzysta z pełnego slotu EN w assetach.
- Font TOEM (39): dynamiczny Unity Font, osadzony TTF (nie TMP/statyczny atlas).
  Małe litery wyglądają jak wersaliki. RC3 naprawiało tylko ĄĘŃŚŹŻ; screeny
  „są”/„przygodę”/„Bieżący” wykazały użycie małych glifów ąęńśźż bez poprawki.
- Wniosek: ustal kod Unicode z faktycznego tekstu, nie ze stylu kroju. Sam hash
  wdrożonego fontu nie dowodzi, że poprawiono glify używane przez etykietę.
- Ostatecznie poprawiono obie wielkości (12 glifów). Akuty: dokładne krzywe z Ó,
  bez skalowania, odstęp 68 jednostek; kropka: kontur oryginalnej interpunkcji;
  ogonki: obły powracający haczyk zaczepiony przy dolnym prawym ramieniu.
  Dla E xMax całej litery leży na górnym ramieniu — zły punkt zaczepienia ogonka.
- Zachowano cmap/glyph order/hmtx i pozostałe kontury. Zaakceptowany font SHA-256
  1910d3aae079c98a79019139b1c890f683856a06baab57c72113badb46edb80f.
- Native na Decku nie startował także BEZ moda; log: DllNotFoundException
  libfmodstudio.so, AudioManager/FMODUnity. Po przejściu na Proton czysta gra
  ruszyła. Nie potwierdzono podejrzenia, że ten incydent powodował asset PL.
- RC6 przygotowano z oryginału Windows, nie przez kopiowanie pełnego Linux assetu.
  Pobrano raw wszystkich obiektów przed zapisem UnityPy; świeży odczyt potwierdził
  237 innych obiektów i 11 języków bez zmian. To warunek konkretnego wyniku,
  nie cofnięcie lekcji o wcześniejszym wadliwym zapisie z wyzerowanymi obiektami.
- Pakowany tylko resources.assets; resS i globalgamemanagers.assets bez zmian,
  kontrolowane hashem przed instalacją. Odrzuć niezgodne zależności/buildu.
- Zmiana native→Proton pozostawia stare backupy: RC6 używa osobnego sluga/stanu
  .toem-proton-pl, a nie .toem-pl. Fixture potwierdziła niezależność i cofnięcie.
- Wykrywanie bibliotek na SD: VDF nowe/stare, symlinki, Flatpak, /run/media/deck/*
  i /run/media/*, brak manifestu, zero/wiele kopii. Symulacja nie dowodzi Decka.
- RC6 .sh/.bat/.ps1: testy Bash na rozpakowanym ZIP (instal/reinstal/deinstal,
  uszkodzone zależności/payload/backup, obce zmiany, dodatkowa biblioteka) OK.
- Nie wymaga WINEDLLOVERRIDES=winhttp: brak BepInEx. Stary plugin pozostaje bez
  potwierdzenia runtime; nie nazywać obu metod „sprawdzonymi w grze”.
- Narzędzia: Python 3.12.3, UnityPy 1.25.4, fontTools 4.66.1, Pillow 12.3.0.
  tools/integrate_proton.py + package/installer/build.py/config-proton.json;
  tools/test_proton_package.py. Szczegółowe hashe/komendy w docs/PAKOWANIE.md.

Build: AppID 1307580, Unity 2019.4.41f1, **IL2CPP** (GameAssembly.so +
il2cpp_data/Metadata/global-metadata.dat, brak Managed/), natywny Linux x86_64
(TOEM.x86_64, UnityPlayer.so). Dev: Something We Made. UnityPy 1.25.4.

## Silnik i miejsce tekstu
- **I2 Localization.** Cały tekst gracza w JEDNYM obiekcie: MonoBehaviour
  `I2Languages` w `resources.assets`, **path_id=197** (~1.65 MB). MonoScripty I2
  (`LanguageSourceData`, `LocalizationManager`, `I2Utils`) w globalgamemanagers.assets.
- **3438 termów × 12 języków**, brak pl. Kolejność języków (= indeks tłumaczenia):
  0 en, 1 sv, 2 ru, 3 es, 4 de, 5 fr, 6 pt-BR, 7 ja, 8 zh-CN, 9 zh-TW, 10 ko, 11 tr.
  3390 termów niepustych (48 pustych SubQuest_Description — zostają puste).
- **PUŁAPKA — TextAssety to NIE tekst.** 81 z 82 TextAssetów to archiwa ZIP
  (nagłówek PK) z grafami A* Pathfinding (Recast Graph / NavMesh): graph0.json,
  node_link2.binary itd. Nazwy `resortDino`, `cityBigTown` to nazwy scen/map, nie
  dialogi. Nie tłumaczyć. Jedyny nie-ZIP TextAsset to plik zapisu.
- **IL2CPP: brak zapisanego typetree** → UnityPy `read_typetree()` na I2 rzuca
  „Expected to read N bytes, but only read 44". Trzeba WŁASNEGO parsera binarnego.
- Rich text gry: `<w=sassy>`, `<j=yell>`, `<w=ghost>`, `<q=heart>`, `<q=sad>`,
  `<c=white>`, `<s=0.75>`. Placeholdery I2 `{0}` i zmienne `@area_home@`,
  `@resort_balloons_total@`. Nazwy regionów to nazwy własne (Logcity, Oaklaville,
  Stanhamn, Kiiruberg, Basto, Homelanda) — nie tłumaczyć.

## Format binarny I2 LanguageSource (round-trip bajt w bajt, tools/i2_tool.py)
Nagłówek MonoBehaviour: m_GameObject PPtr(12) + m_Enabled(i32) + m_Script PPtr(12)
+ m_Name string ("I2Languages", align4) + 3× i32 + **mTerms count (i32)**.
Każdy TermData (string = i32 len + bytes UTF-8 + align4):
  Term:string, TermType:i32, nLang:i32(=12), 12×Translation:string,
  nTouch:i32(=12), 12×Touch:byte, align4, EXTRA:i32(=0).
Potem mLanguages: 3× i32, nLang(i32), 12× LanguageData(Name:string, i32, Code:string,
2× i32), następnie metadane Google Sheet + inty. Round-trip = identyczny bufor.

## Integracja — DWIE sprawdzone metody

### A) Chirurgiczna podmiana resources.assets (copy-installer, Linux natywny)
- **KLUCZOWA PUŁAPKA: UnityPy 1.25.4 `env.file.save()` PSUJE ten build** — zeruje
  dane 237 z 239 obiektów (byte_size→0 dla tekstur/materiałów/scen/prefabów UI).
  Zapisują się tylko obiekty jawnie dotknięte (font 39, I2 197). Skutek: gra startuje
  w pustej białej scenie bez menu. Kontrola „ponownego odczytu" TYLKO zmienionych
  obiektów tego NIE wykrywa — trzeba sprawdzić WSZYSTKIE obiekty (get_raw_data len!=0).
- **Rozwiązanie: chirurgiczna podmiana surowych bajtów** (tools/surgical_patch2.py).
  ObjectInfo v21: rekord = path_id(i64 LE) + byte_start(u32 LE) + byte_size(u32 LE),
  **stride 20**, byte_start względne do data_offset. Podmień blob obiektu w sekcji
  danych, zaktualizuj byte_size, przesuń byte_start wszystkich obiektów o start >
  zmienianego, popraw file_size (BE u32 @4). Weryfikacja: 239/239 obiektów czyta się,
  0 wyzerowanych, wszystko poza 39/197 bajt w bajt == oryginał. Potwierdzone.
- Font blob (path_id=39): m_Name("TOEM") + metryki, prefix długości m_FontData @72,
  potem TTF, 42 B ogona ("Toem Western" fallback). Podmiana: head + new_len + new_ttf
  + tail.
- Slot PL = idx 11 (nadpisany turecki). Gracz wybiera w grze „Turkish". Puste PL →
  fallback do EN w slocie (brak pustek w menu).

### B) Plugin BepInEx 6 IL2CPP (Windows/Proton; Linux wymaga Protona)
- Hook I2 bez patchowania assetu: Harmony + **refleksja** (interop TOEM powstaje
  dopiero przy 1. starcie z BepInEx, brak referencji w czasie kompilacji). Postfix na
  `LocalizationManager.GetTermTranslation/GetTranslation/TryGetTranslation` — podmiana
  po termie z pl.tsv → **PL niezależnie od wybranego języka** (nie trzeba tureckiego).
  GetTermTranslation (surowy, przed {0}) zawsze nadpisuj; GetTranslation pomijaj gdy PL
  ma `{` (parametry zastosuje hook surowy).
- Font: TOEM to dynamiczny Font (m_FontData TTF, 0 prerenderowanych). FontFallback
  kopiuje TOEM_pl.ttf do katalogu fontów OS + próbuje Font.CreateDynamicFontFromOSFont
  + fallbackFonts przez refleksję.
- **Blokada Linux natywny:** brak offline zgodnego bootstrapu BepInEx 6 IL2CPP Linux
  (libcoreclr.so net6 + run_bepinex.sh + libdoorstop.so). Dystrybucja Blue Prince ma
  tylko Windows CoreCLR. Dla Linux użyj metody A lub BepInEx przez Proton.

## Font
- Font `TOEM` (resources.assets path_id=39): dynamiczny TrueType (glyf), unitsPerEm
  1000, FontForge. Ma ł Ł ó Ó, **brak 14: ą ć ę ń ś ź ż Ą Ć Ę Ń Ś Ź Ż**. Uzupełniony
  fontTools (tools/fix_font.py): bazy a/c/e/n/s/z + ręcznie rysowane akcenty (akut,
  kropka, ogonek). PUŁAPKA fontTools: dodawać glify przez `glyf.glyphs[name]=g` i
  `hmtx.metrics[name]=...` (NIE `glyf[name]=`), inaczej maxp.recalc rzuca
  AssertionError (desync glyphOrder vs glyphs). Podgląd Pillow zaakceptowany (ogonki
  Ą/Ę poprawione). **Font `NaikaiFont-noHearts`** (sharedassets1, 36 MB) ma komplet PL.
- m_FontData jest WEWNĄTRZ resources.assets (nie w .resS) — podmiana nie rusza resS.

## Platformy / pułapki / testy
- AppID z appmanifest_1307580.acf (name TOEM, installdir TOEM).
- NIEPOTWIERDZONE: rendering dynamicznego fontu PL w Unity 2019.4 (test w grze).
  Pierwsza instalacja metodą UnityPy save dała białą scenę (patrz pułapka wyżej) —
  cofnięta; metoda chirurgiczna zainstalowana, 239/239 obiektów czyta się. Czy menu
  renderuje PL i polskie glify — do potwierdzenia przez użytkownika na żywo.
- Copy-installer: cykl instal/reinstal/deinstal OK na sztucznym drzewie i na grze
  (backup pierwszego stanu w .toem-pl/base + operations; odinstalowanie przywraca
  oryginał — potwierdzone sha256).

## Narzędzia
UnityPy 1.25.4, fontTools 4.66.1, Pillow 12.3.0 (wspólny venv). Własny parser I2
(i2_tool.py) i chirurg (surgical_patch2.py) — stdlib struct. Copy-installer z toolboxu.
