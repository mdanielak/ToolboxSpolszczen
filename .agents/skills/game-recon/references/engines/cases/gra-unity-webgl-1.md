# Gra Unity WebGL #1 — Unity 2020.2 WebGL / IL2CPP, kontener UnityWebData1.0, stringi w MonoBehaviour bez typetree, TMP SDF + fonty legacy

Studio / seria: — (tytuł pominięty).
Silnik: Unity 2020.2.2f1, eksport **WebGL** / IL2CPP (metadata v27); uruchamiana lokalnym serwerem HTTP
dołączonym do gry (`miniweb.exe`) i przeglądarką; dane w `Build/*.data` (+ `*.js` asm.js, `*.mem`).
Tekst: MonoBehaviour z rekordami gry (`TEXT_n`, `DG_n`) + komponenty scen (`Text`, `TextMeshProUGUI`) — 6967 unikalnych tekstów.
Fonty: 7 TMP SDF statycznych + 7 dynamicznych fontów legacy (osadzone TTF). Glosariusz: brak.
Źródło: projekt lokalny (`docs/ANALIZA.md`, `EKSTRAKCJA.md`, `FONT.md`), 2026-11-01. Stan: fonty i tekst zintegrowane; wygląd w grze ocenia użytkownik.

## Kontener i ekstrakcja
- `*.data` = **UnityWebData1.0**: 16 B `UnityWebData1.0\0`, u32 `dataOffset`, potem wpisy
  `offset, size, pathLen, path`; w środku m.in. `data.unity3d` (UnityFS, 12 plików serializowanych),
  `global-metadata.dat`, `resources.resource`, `sharedassets0.resource`. Własny czytnik/pisarz kontenera.
- „DLC” dystrybuowane jako podmieniony `*.data` (różnica ~90 bajtów warunków odblokowania) — to wariant
  danych, nie nowa treść; ekstrakcję rób z wariantu, który faktycznie zostanie zainstalowany.
- IL2CPP bez typetree → MonoBehaviour czytane surowo: skan tokenów stringów (i32 długość + UTF-8,
  wyrównanie 4). Mówca = najbliższy wcześniejszy token 2–6 wielkich liter. Komponenty scen po stałych
  offsetach pól (`Text` 144, `TextMeshProUGUI` 88 — sprawdź dla swojej wersji). Filtr „czy to proza”
  odrzuca ID, warunki, ścieżki, base64.
- **Pułapka:** skan zachłanny zgubił 411 tekstów (tokeny zagnieżdżone w tablicach, znaki spoza ASCII
  „…”, „–”) — gęsty skan z krokiem 4 je znalazł; podmiana też musi być gęsta, nie zachłanna.
- Deduplikacja po tekście; jeden klucz → wszystkie lokalizacje `(plik, path_id, offset, len)`.

## Fonty
- TMP SDF: tabele glifów i atlasy rozszerzone (512→1024, 1024→2048), glify z rasteryzatora SDF
  kalibrowanego per font (RMSE ≈ 1 poziom alfa) z wektorów oryginalnych TTF/OTF (CFF: metryki przez `BoundsPen`).
- **Pułapka:** poprawka objęła najpierw 5 z 7 assetów TMP — brakujące `Ą` w jednym kroju TMP brał
  z domyślnego fontu (inna grubość i ogonek). Sprawdzaj **wszystkie** TMP, nie tylko główne.
- Fonty legacy dynamiczne: dwa TTF bez PL → Unity rysował polskie litery awaryjnym Arialem (mieszana
  typografia na zrzutach). Glify dopisane z konturów fontu (acute z `acute`, ogonek ze skalowanego
  `comma`, kropka z `period`, belka Ł z `hyphen`); TTF ponownie osadzony z prefiksem długości i wyrównaniem 4 B.
