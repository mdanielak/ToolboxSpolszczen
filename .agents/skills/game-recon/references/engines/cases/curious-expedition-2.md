# Curious Expedition 2

- **Studio / Wydawca**: Maschinen-Mensch / Thunderful Publishing
- **Platforma / Sklep**: PC (Steam), Unity 2020.3.14f1 (64-bit Windows, IL2CPP)
- **Slug**: `curious-expedition-2`
- **Data opracowania**: 2026-11-08

## Tekst i ekstrakcja
- **Lokalizacja pakietu**: `CE2_Data/StreamingAssets/aa/StandaloneWindows64/872221cd279792b7be5ef2da8bc5036a.bundle` (Unity Addressables).
- **Format**: 3 pliki CSV w kodowaniu UTF-8 pod ścieżką `Assets/TCE-data/langs/en/`:
  - `official.csv` (8 wpisów)
  - `ui.csv` (632 wpisy)
  - `entities.csv` (9 326 wpisów, w tym wpis specjalny `@vars`)
  - Łącznie: **9 966 wierszy** (~135 000 słów).
- **Zmienne i tagi**:
  - Zmienne postaci: `$name`, `$firstName+temp1`, `$lastName+temp2`, zaimki `$he`, `$him`, `$his`.
  - Warianty losowe w nawiasach kwadratowych `[opcja1|opcja2|...]` wymagają bezwzględnego zachowania liczby gałęzi (1:1 względem EN).
  - Tagi RichText/TMP: `<b>`, `<i>`, `<color=#...>`, `{sword}`, `{sanity}`.
- **Narzędzia**: UnityPy do bezstratnej podmiany `TextAsset` w bundlu bez naruszenia pozostałych 8 języków.

## Fonty i polskie znaki
- **Renderer**: Unity TextMeshPro (TMP SDF, Distance Field shaders).
- **Stan wyjściowy**: Europejskie fonty w `CE2_Data/resources.assets` (`eu_narrator` pid 10735, `eu_small_ui` pid 10736, `eu_themed_ui` pid 10737, `eu_themed_world` pid 10738, `eu_tiny_ui` pid 10739) posiadały w statycznych atlasach jedynie 5 polskich liter (`ł, ń, ó, Ł, Ó`). Brakowało 13 znaków (`ą, ć, ę, ś, ź, ż, Ą, Ć, Ę, Ń, Ś, Ź, Ż`), a domyślny łańcuch fallbacków kierował do fontów azjatyckich (puste kwadraty w grze).
- **Rozwiązanie**: W `resources.assets` znajduje się natywny obiekt `LiberationSans SDF - Fallback` (pid 10455) w trybie DYNAMIC, spięty z `LiberationSans.ttf` (posiada 18/18 znaków PL).
- **Sposób integracji**: Wstrzyknięcie PPtr pid `10455` do tablicy `m_FallbackFontAssetTable`:
  - W `eu_small_ui` (pid 10736, offset fallbacku 14648) zastąpiono 4. slot (zh_TW pid 10752) wartością `10455`.
  - W `eu_themed_ui` (pid 10737, offset fallbacku 319044) zastąpiono zduplikowany 4. slot (zh_CN pid 10750) wartością `10455`.
  - Zero zmian rozmiaru assetu, 100% stabilności i bezproblemowe generowanie brakujących glifów SDF w locie.

## Dystrybucja i instalator
- **Format**: Instalator kopiujący (PowerShell / BAT dla Windows, bash dla Linux / Steam Deck).
- **Payload**:
  - `CE2_Data/StreamingAssets/aa/StandaloneWindows64/872221cd279792b7be5ef2da8bc5036a.bundle`
  - `CE2_Data/resources.assets`
- **Weryfikacja**: Automatyczna kopia zapasowa w `.<slug>-pl/base/`, pełna deinstalacja przywracająca sumy kontrolne SHA-256 oryginału.
