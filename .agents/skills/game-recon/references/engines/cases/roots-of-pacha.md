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
