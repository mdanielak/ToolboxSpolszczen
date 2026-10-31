# Roots of Pacha

## Gra i środowisko
- **Gra / AppID**: Roots of Pacha (Steam AppID: 1245560), wersja 1.3.1 (build 22520504).
- **Silnik**: Unity 2021.3.26f1 (Mono x64, Windows / Linux natywny).
- **Zarządzanie zasobami**: Unity Addressables 1.19.19.

## Tekst i lokalizacja
- **Lokalizacja plików**: Teksty gracza znajdują się w bundlach Addressables w folderze:
  `Roots of Pacha_Data/StreamingAssets/aa/StandaloneWindows64/locales_assets_assets/game/i18n/languages/`
  jako TextAsset w formacie JSON (`{"UUID": "tekst"}`) osobno dla języków (np. `pt_locales.json_<HASH>.bundle`).
- **Język bazowy**: Angielski nie ma własnego bundla locales – teksty bazowe EN znajdują się w polach `content` obiektów `MonoBehaviour` (ScriptableObjects typu `LocalString`).
- **Formatowanie dialogów**: Gra korzysta z biblioteki **SmartFormat**:
  - Obsługuje tagi `[[%p ...]]`, `[[%wc]]`, `[[%e ...]]`, tagi formatowania `<b>`, `<i>`, `<color>`.
  - Liczba mnoga w SmartFormat: silnik wspiera pełną polską 3-częściową formę: `{n:p(pl):gracz|gracze|graczy}`.
  - Wybory płci i warunków: `{X:choose(Male|Female):on|ona}`.

## Typografia i fonty
- **Główny font UI/dialogów**: `PixelOperator` (pixel-art).
- Oryginalny font w grze posiadał tylko 2/18 polskich znaków diakrytycznych (`ó`/`Ó`).
- **Poprawka fontu**: Skrypt Python `fontTools` (`patch_pixeloperator_pl.py`) dorysował 16 brakujących polskich glifów (`ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ`) z zachowaniem metryk i stylistyki pixel-art (belki ł/Ł 1px symetryczne wokół trzonu, ogonki jako haczyk cedilla).
- Alternatywny wbudowany font ułatwień dostępu (`NotoSans`) posiada pełne polskie glify, ale wymuszenie go (`IsPixelArtFont = false`) psuje pikselowy klimat retro.

## Integracja i dystrybucja (dwie metody)
1. **Zalecana nakładka BepInEx (bez modyfikacji plików gry)**:
   - BepInEx 5.4.x (Mono x64).
   - Wtyczka C# `RootsOfPachaPL.dll` patchująca `LocalString.Translation` oraz `LocalString.Content` przez Harmony.
   - Wtyczka zasila slot języka English danymi z pliku `pl.json` (`{ "UUID": { "Source": ..., "Target": ... } }`).
   - Posiada wbudowany **source-check** (`entry.Source == local.GetRawContent()`) – przy aktualizacji gry niezgodne teksty wracają bezpiecznie do oryginału bez crasha.
2. **Bezpośrednia podmiana bundla Addressables (bez modów)**:
   - System Addressables w tej grze **nie weryfikuje sum kontrolnych CRC** lokalnych bundli ze `StreamingAssets`.
   - Podmiana TextAssetu w `pt_locales.json_<HASH>.bundle` za pomocą `UnityPy` pozwala na grę po polsku po wybraniu w menu języka *Português*.

## Narzędzia
- `UnityPy` (1.25.x) do ekstrakcji i podmiany TextAsset w bundlach.
- `fontTools` (4.x) do generowania glifów w foncie TTF.
- `BepInEx` 5.4.23.x (Mono x64) + `HarmonyX`.

## Naprawa wyboru fontu — 2026-10-27, Windows x64, gra 1.3.1

- Poprzednia DLL z main wymuszała NotoSans w ApplyFonts, IsPixelArtFont
  i po zmianie języka. Kiro v2 miało generator glifów, bez aktywnej integracji.
- Plugin 0.9.1 respektuje UseAlternativeFonts. Osobny pixel-fonts-pl.bundle
  (26 KB) dostarcza cztery rozszerzone fonty do pięciu dynamicznych TMP.
- Pozostają natywne statyczne atlasy, metryki, rozmiary i tryby renderowania.
  Źródła dynamicznych TMP zmienia hook przed FontsFallbackChains.Apply.
- Generator tools/build_pixel_fonts.py używa UnityPy/fontTools; oryginalne
  bundle są wyłącznie odczytywane. Ponowny odczyt: cztery fonty po 18/18 PL.
- Ważne: FontsFallbackChains.Load ładuje dynamiczne assety równolegle;
  kolejność dopisania zależy od ukończenia. Po Noto→Pixel Noto potrafiło
  poprzedzać PixelOperator-Dynamic i przejmować polskie glify.
- Samo ReadFontAssetDefinition/ForceMeshUpdate nie naprawia złej kolejności.
  Po Apply ustawiono PixelOperator przed międzyrodzinnymi fallbackami,
  a po ApplyFonts odświeżono tablice TMP oraz geometrię tekstu.
- Runtime PASS: Pixel→Noto→Pixel, pięć stylów, 18/18 PL i zgodne IsPixelArtFont.
  Dowód projektu: reports/runtime/prototype-20261027-170653/smoke.json
  i pixel-1.png, noto.png, pixel-3.png. Sprawdzano faktyczny font każdego glifu.
- Zwykły start bez flag smoke również poprawny; plugin 0.9.1, 19 207 wpisów.
- Test dotyczył menu i próbek pięciu TMP; bez dialogu w rozgrywce/save/multiplayer.
  Preferencję fontu przywrócono, własne procesy zamknięto.
- Nie zmieniono pl.json ani oryginalnych zasobów. Backup starej DLL w
  reports/font-fix-20261027/before. Release build: 0 błędów, 0 ostrzeżeń.
- Narzędzia/środowisko: Unity 2021.3.26f1, BepInEx 5.4.23.x,
  .NET netstandard2.1, UnityPy 1.25.x i fontTools 4.x.

## Review, wyjątkowe decyzje i paczka — 2026-10-28–31

- Po wcześniejszych rundach potrzebne było odróżnienie walidacji technicznej
  całego korpusu od rzeczywistego przeglądu EN↔PL. `review_tools.py validate`
  objął 19 207 kluczy, natomiast `batches/show` pomija identyczne PL==EN.
- Osobna lista `completeness` obejmowała 225 takich wpisów; nazwy własne,
  potrawy i oznaczenia nie są automatycznie błędami. Sekwencyjny przegląd
  pozostałych 18 982 pozycji dał 405 propozycji, zatwierdzonych przez autora.
- Szablony gramatyczne SmartFormat, w tym zagnieżdżone `PlayerCount` i `list`,
  wymagają zachowania argumentów oraz osobnej oceny odmiany nazwy gracza.
  Poprawność walidatora nie dowodzi właściwego renderowania każdej liczby.
- `:p(pl):` występuje jako wcześniej testowana możliwość SmartFormat, ale
  projektowy adapter potrafi odrzucić zmianę składni; nie obchodź checka przez
  usunięcie znacznika. Konkretny problem form liczby mnogiej pozostaje otwarty.
- Użytkownik odrzucił siedem zmian z wcześniejszej partii już po jej nałożeniu.
  Przywrócono je nowym `review-fix07.json`, bez przepisywania historii starej
  rundy; pozostałe 405 propozycji zapisano w `review-fix06.json` i nałożono.
- W menu ekwipunku `Belts` to pasy do przenoszenia przedmiotów/narzędzi,
  a ulepszenia pasów zwiększają liczbę slotów; nie zakładaj kategorii odzieży
  ani nie zastępuj ich automatycznie plecakiem. Dowód: samouczek i opisy gry.
- Przy Windows blokada otwartego `REVIEW.md` uniemożliwiła `os.replace`,
  mimo dostępu do zapisu. Narzędzie cofnęło zmiany; identyczność potwierdzono
  hashami. Kolejne apply wykonano i zwalidowano na pełnej kopii, po czym oba
  wyniki przeniesiono z kontrolą zmian, kopią zapasową i procedurą przywracania.
- Paczka Windows portable BepInEx 5.4.23.4 zawiera plugin, słownik oraz własny
  bundle PL pod `assets/`; obecny plugin wyszukuje ten katalog z fallbackiem
  do starszej ścieżki. Zmiana ścieżki i finalny ZIP nie zostały uruchomione
  w grze. Test fontów w menu dotyczy wcześniejszej DLL i lokalnej instalacji.
- ZIP RC3 porównano z RC2: wyłącznie instrukcja i manifest uległy zmianie;
  odczyt, sumy i rozpakowanie na kopii sprawdzono. Nie oznacza to testu gry,
  dialogu, zapisu, multiplayera ani obsługi Linux/Proton/Steam Deck.
- Źródłowy `CZYTAJ_MNIE.txt` zachowuje strukturę szablonu, ale kroki muszą
  odpowiadać nakładce: brak instalatora, automatycznych backupów i uninstallera;
  usuwanie tylko plików wydania i odtworzenie wcześniejszych wersji.
