# Anvil Saga — Unity 2019.2.10f1 / Mono / Windows x64

Stan dowodów: 2026-10-14; gra 1.1.1-Production, Steam AppID 1587540, build 14009463. Linux oznacza uruchamianie wersji Windows przez Proton, nie natywny build gry.
Projekt: `AnvilSaga_PolishTranslation`; paczka 0.1.0 ma ten sam payload co RC2. To lekcja z konkretnego buildu, nie uniwersalny patch Unity.

## Tekst, eksport i integracja
- `resources.assets`: 2723 TextAsset; Locale pathID 6596, 9815 wierszy, siedem kolumn rozdzielanych `_`. Zachowano kolejność i pięć duplikatów (pierwszy wygrywa).
- PL zajmuje RU; EN jest używane także do portretów/markerów i musi pozostać nietknięte. Parser nie usuwa cudzysłowów; nieznany klucz zwraca wejście, `Locale.Get` zamienia literalne `\n` na nową linię.
- `tools/text_assets.py export`, `roundtrip`, `build`, `font-test` zachowują natywne TextAsset/JSON; walidują parser gry, placeholdery, inne kolumny i odczyt nowego pliku. Komendy wymagają zweryfikowanych, czystych źródeł oraz zwykłego Pythona bez `-O` (kontrole autora używają assert).
- Ukończono 9815 pozycji + 437 dodatków + 24 teksty scen/credits = 10 276 wierszy; 95 świadomych równości PL/EN. 104 poprawki review sprawdzono także w Locale odtworzonym z końcowego ZIP RC2.
- Literał można dodać do Locale tylko po potwierdzeniu drogi przez `L.G`/`L.N`; zachowano fallback innych języków. Cztery komunikaty `Not found` w parserze nie przechodzą ponownie przez lokalizację i pozostały EN.
- Zmiana etykiety RU na „Polski” objęła 10 list w ośmiu scenach, bez zmiany indeksów języków. Cztery naprawy składni JSON dodały cztery znaki, zachowując 23 odwołania; braków fabuły nie uzupełniano z domysłu.
- Import RC2: ponownie otwarto 78 704 obiekty resources; poza Locale i czterema naprawami JSON obiekty/externals/źródło niezmienione. Hash wyniku `39ef873299fe3abf5184d2a1bcaefa1c1f02812bfc98b2002451986046249f7b`.
- Pułapki: okrojony typetree (przykładowo 44 zamiast 376 bajtów MonoBehaviour) nie nadaje się do zapisu całości; UnityPy 1.25.4 `get_raw_data()` odczytuje stare bajty, a oczekujący zapis jest w `.data`. Wynik zawsze otwierać ponownie.
- Odczyt CSV audytu IL bez `newline=''` normalizował siedem literałów CR do LF; po poprawce kwalifikacja zachowała oryginalny tekst, ID i kolejność wszystkich 16 458 wystąpień.

## Fonty — dowody i poprawka pojemności
- Zbadano 490 etykiet TMP, 11 TMP_FontAsset i 8 źródłowych Font. 487 etykiet wskazuje trzy AlphaPixels: resources:78187 (242), sharedassets1:274 (90), sharedassets2:1395 (155).
- Źródło `resources:10009 AlphaPixels` ma 18/18 PL; trzy TMP mają 0/18 w zapisanych tablicach, lecz Dynamic=1 i podłączone źródło. Sam TTF ani pusty zestaw PL w dynamicznym atlasie nie dowodzą wyniku renderowania.
- Referencje oraz IL MenuScript/SettingsManager potwierdzają defaultFontTMP dla EN/RU i defaultFont dla OnGUI. ChristmasScene `level5:2233` ma osiem zastanych pól fontów NULL; nie naprawiano ich z domysłu.
- Pozostałe trzy etykiety używają neodgm/NotoSansSC; koreańskich nazwisk credits nie należy globalnie przełączać na AlphaPixels. Ostateczne podmiany fontów w runtime NIEPOTWIERDZONE.
- Atlasy Alpha8 mają 8192², 4096² i 1024²; mały był niemal pełny. Prostokąty freeRects nakładają się, więc suma ich pól nie jest miarą wolnego miejsca.
- W DLL tego TMP potwierdzono ładowanie źródła i dodawanie przez FontEngine z freeRects/usedRects; nie ma użytecznego przełącznika MultiAtlas zastosowanego w nowszych projektach. Nie przenosić tamtej recepty w ciemno.
- `tools/font_patch.py` przyjmuje tylko źródło SHA256 `2010f10f341419b023c565736df5477f8af6de3af1813501391a64fb03d82a76`; zmienia kopię sharedassets2, nie TTF.
- Powiększono Alpha8 1024→2048 bez resamplingu: stare wiersze bajtów pozostają w tych samych współrzędnych Unity, nowe pole jest zerowe; 1 mipmap/readable bez zmian. Pillow nie generuje tutaj SDF.
- Dodano wolne obszary `(1024,0,1023,2047)` i `(0,1024,1024,1023)` nieprzecinające starych rects. Zachowano znaki/glify/metryki oraz 83 zastane rozbieżności znak→indeks; indeksy 18 liter PL nie kolidują ze starymi glifami.
- Zmieniono wymiary fontu i `_TextureWidth/Height` jedynego materiału odwołującego się do tej tekstury. Padding=9, renderMode=4165, GradientScale=10 pozostały. Układ prefiksu/legacy sprawdzono w DLL; surowy zapis zachował nieinterpretowany ogon zamiast serializować niepełny typetree.
- Offline PASS po nowym odczycie: 1462 obiekty, zmienione wyłącznie 1395/7/6; porównano stare piksele, tablice, ogon, pozostałe pola i externals. Wynik SHA256 `6e73aa6e9a2fc1b66e0307ce94dd635b2bdb72aec486751102249f39d577bb9f`.
- To sprawdzona poprawka pojemności, NIE dowód wygenerowania polskich glifów. Akceptacja użytkownika obejmowała próbkę i wygląd źródłowego TTF w Pillow, nie TMP/SDF. Brak szczegółowego dowodu renderowania 18 liter, masek i szerokości UI: NIEPOTWIERDZONE.

## Narzędzia, paczka i zakres testów
- Python 3.12.3; UnityPy 1.25.4, Pillow 12.3.0, fontTools 4.66.1 we wspólnym venv; dnfile 0.18.0/dncil 1.0.2/pefile 2024.8.26 lokalnie. IL czytano statycznie, nie wykonywano bibliotek gry.
- Helper BTPLD001: Go 1.27.2, stdlib, statyczny Linux/amd64 i cross-build Windows/amd64; gracz nie potrzebuje Go/Pythona. Dziesięć delt RC2 odtworzyły niezależnie Go i Python, z kontrolą rozmiarów/SHA256; format delta nie rozstrzyga praw dystrybucji.
- RC1: test/vet, 18 scenariuszy instalatora Linux i pełny install/repeat/uninstall na kopii PASS. RC2: końcowy ZIP install → odczyt 104 poprawek → uninstall bez Deltas PASS; nie powtarzano wszystkich scenariuszy RC1.
- Pierwszy backup zachowuje stan zastany, nie zawsze czystą grę; Bash publikuje go hardlinkiem. Po timeout 120 s zachowano diagnostykę/blokadę testową i dokończono z 360 s, nie uznając przerwanej próby za sukces. Nie dowodzi to odporności na utratę zasilania.
- RC2 zainstalowano lokalnie za zgodą użytkownika: potwierdzone hashe 10 wyników i 10 backupów; asystent nie uruchomił gry. Od tego momentu katalog gry nie jest czystym źródłem eksportu/delt; potrzebne są zweryfikowane oryginały z backupów.
- Użytkownik w CZYTAJ_MNIE 0.1.0 zadeklarował test Linux/Steam Deck, bez szczegółowego zakresu; nie rozszerzać tego na każdy font/ekran. Test Windows/PowerShell niewykonany. Pełne pokrycie grafik i 25 wystąpień IL nadal nierozstrzygnięte.
- 0.1.0 przepakowano bez Sources/logów: 21 plików, 10 delt, 2 helpery, 6 instalatorów/wrapperów, instrukcja, LICENSE/PATENTS Go. Źródła pozostały w projekcie; payload identyczny z RC2, zmieniono tylko numer instalatorów. CRC/lista/bajty/bash/help PASS, bez nowego cyklu instalacji.

Dowody projektu: `docs/FONT.md`, `docs/EKSTRAKCJA.md`, `docs/PAKOWANIE.md`, `tools/font_audit.py`, `tools/font_patch.py`, `tools/text_assets.py`, `tools/qualify_code.py`, `package/installer/`; wyniki `work/integration-review-rc2.log`, `work/review-final-static.log`, `work/installer-tests-rc2/summary.txt`, `work/package-tidy-0.1.0/summary.txt`. Nie uruchamiać ponownie buildów podczas samego zapisu lekcji.
