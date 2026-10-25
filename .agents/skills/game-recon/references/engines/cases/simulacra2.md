# SIMULACRA 2 — sprawdzone lekcje (2026-10-15)

## Build, narzędzia i dowody
- Steam AppID 1011190; ekran użytkownika: 2.4.1144.353. Unity 2019.2.17f1, UnityFS v6, Windows x64 / IL2CPP metadata v24; Linux korzysta z Proton, nie natywnego gracza Unity.
- Dokładne źródła przypięte SHA w projekcie `SIMULACRA2_PolishTranslation`, `translation/code-sources.json`, manifestach i konfiguracjach paczek; nie przenosić offsetów na inny build.
- Użyte środowisko projektu `.venv/bin/python`: Python 3.12.3, UnityPy 1.25.4, Pillow 12.3.0, fontTools 4.66.1, lz4 4.4.5. Cpp2IL 2022.0.7 rozpoznał 4765/7896 metod — nie pełny kod.
- Źródła dowodów: `docs/{EKSTRAKCJA,FONT,OPENSANS,PAKOWANIE,DATA,POSTEP}.md`, raporty readbacku oraz wskazane niżej screenshoty i potwierdzenie użytkownika. Przy tym zapisie lekcji nie uruchamiano nowych testów ani gry.

## Tekst i eksport/import
- Natywne JSON TextAsset: PhoneDatabase_EN, UI_EN, Achievements, QuestJson, contacts_config i starszy SubtitlesJson; poza nimi TMP, dodatkowe komponenty, tekstury/siatki i literały IL2CPP. Polski zastępuje slot EN.
- `tools/localization.py export` (projektowy Python) wykonuje jednorazowy eksport i odmawia nadpisania; round-trip JSON bez zmian był identyczny bajtowo. Import TMP podmienia rozpoznany fragment stringa, nie rekonstruuje nieznanej pełnej klasy.
- Komenda sprawdzonej bazy Open Sans: `.venv/bin/python tools/localization.py build --folder pl --output integrated-opensans-v12 --sample-font --font-capacity --opensans`. To budowa kopii, nie instalacja; nie uruchamiać ponownie na istniejący wynik.
- Nakładka v13b wymaga osobnego `tools/screenshot_ui_fix.py` i pinowanej bazy v12. Sam zwykły build nie zachowuje tej późniejszej poprawki.
- Wynik otwierano ponownie przez UnityPy i porównywano dane pozostałych obiektów. W `font_capacity.digest` stary backing stream po zapisie zwracał wcześniejsze bajty: do oczekiwanego hasha użyto `ObjectReader.data`, a readback wykonano z nowego pliku.
- Dwa rekordy tej samej ścieżki `taylor-corrupt` zawierają różne kwestie: zachować kolejność i wystąpienia. Brak znalezionego konsumenta starszego SubtitlesJson nie dowodzi nieosiągalności.
- Poprawiony tekst sceny może zostać nadpisany: TMP jakości grafiki zmieniono na „Pełna”, lecz `PhoneDatabase_EN.text20` nadal wstawiał „Normalna”. Poprawiono również źródło runtime.

## Fonty — dwa odrębne problemy i zakres potwierdzenia
- Rozpoznano 83 TMP_FontAsset (serializacja 1.1.0). Obecność kompletu PL w TTF ani ustawienie Dynamic nie dowodzą, że atlas pomieści i wyrenderuje znaki.
- Pierwszy globalny fallback Liberation Sans miał za mało miejsca: w `/422` nie mieściło się 17/18 liter PL. `tools/font_capacity.py` powiększył dynamiczne atlasy `sharedassets0.assets/422` i `/424` z 512²/1024² do 2048².
- Zachowano stare piksele Alpha8 bez resamplingu, współrzędne glifów, metryki, padding i źródła; dodano rozłączne freeRects i poprawiono wymiary wszystkich trzech znalezionych materiałów, także osobnego presetu menu. Ponowny odczyt sprawdza piksele i tablice.
- Screenshoty użytkownika RC3 z 2026-10-14 pokazały zniknięcie kwadratów w oglądanych opisach, ale w „WYJDŹ DO MENU GŁÓWNEGO” Ź i Ł nadal były węższe. Nie był to kolejny brak miejsca: etykieta używała statycznego Open Sans Bold `/8688`, bez tych znaków i bez źródła, więc fallback mieszał kroje.
- Rozwiązanie RC4: `tools/opensans_support.py` podłączył sześć oryginalnych TTF Open Sans do siedmiu TMP (Bold, Regular, Semibold, Light, Italic i dwie kopie LightItalic), włączył Dynamic i powiększył atlasy do 2048², zachowując dawny SDF. Brakujące glify generuje TextCore, nie Pillow ani ręczne rozciąganie liter.
- Źródło: oficjalne google/fonts, commit `4e24bf1805f1526cd1ce3e39447d5f8e6f1f6b67`, katalog `apache/opensans`; hashe TTF przypięte w skrypcie, Apache-2.0 dołączone do ZIP. Build nie pobiera sam fontów z sieci.
- Offline potwierdzono 2058 mapowań character→glyph zgodnych z TTF, maksymalną różnicę advance 1/128 px i 18/18 PL w każdym źródle. Dwa legacy `opensansCredit-*` nie przeszły zgodności indeksów, więc nie podłączono im źródła w ciemno.
- **Dowód runtime, ograniczony:** 2026-10-14 po instalacji RC4 użytkownik odpowiedział „Potwierdzam, działa” na prośbę sprawdzenia wskazanej etykiety menu i ustawień grafiki. Potwierdza zgłoszoną poprawkę glifów/etykiety, nie wszystkie siedem fontów, czaty ani pełne pokrycie gry. Autor gry nie uruchamiał.
- Osobny Suez One `/8685` nadal miał problem pojemności: komplet PL w TTF, za małe wolne prostokąty na Ą/Ś/Ć. v13b rozszerzyła jego atlas `/936` do 2048² i materiał `/78`, zachowując stare dane; 208 mapowań zgodnych. Akceptacja próbki i readback nie potwierdzają generowania SDF — runtime **NIEPOTWIERDZONE**.
- Litery ROZPOCZNIJ/POTWIERDŹ zmniejszał auto-fit do starych wąskich sprite'ów. v13b użyła nowej małej tekstury oraz szerszych Sprite/RectTransform, bez naruszania sąsiadów; próbka zaakceptowana, wygląd w grze **NIEPOTWIERDZONY**.
- Starszy Arial, pozostałe rodziny i wszystkie łamania tekstu pozostają **NIEPOTWIERDZONE**. Liberation Sans zachowano jako pierwszy globalny fallback, nie jako dowód zgodnego kroju każdego napisu.

## Dostawa i pułapki
- Delty COPY/ADD zamiast pełnego kontenera: 38 oryginalnych Font wyłącznie COPY; sześć nowych licencjonowanych TTF wyłącznie ADD, z jawną listą ID/typów/nazw/hashy. Nie wyłączano ogólnej kontroli fontów. UnityFS odtwarzany bez kompresora odbiorcy; RC4 readback wszystkich 49996 obiektów zgodny.
- `tools/original_source.py` wybiera hash-zweryfikowane EN z gry albo pierwszego backupu instalatora, nigdy zainstalowane PL jako bazę. W mapowaniu węzłów delty trzeba było uwzględnić również `unity_builtin_extra`.
- Helper Go (CGO=0, amd64/v1) oddziela zależności autora od gracza. Historyczny ZIP RC4 SHA `29b969f3b3bf2157932ee2bc763e991d9b26ef2abfe43f8ec4e9ffa39a40ee69`: 21 testów Linux na sztucznych drzewach PASS, m.in. upgrade, backup, cofanie i rollback (`work/package-tests-_g4xfoxb/result.json`).
- To nie dowodzi Windows/PowerShell, urządzenia Steam Deck/Flatpak ani odporności na utratę zasilania. Nie powtarzano testów niezmienionego instalatora podczas zapisu lekcji.
- `DateStringSet.Update` nadpisuje polski TMP datą z kodu. Współdzielone `en-US` służy także parserom poczty/galerii: nie zamieniać go globalnie tylko dla wyglądu paska. Diagnozę oparto na instrukcjach, bo pseudokod Cpp2IL był miejscami błędny.
- Oddzielny eksperyment `0.1.2-date-test1` tłumaczy wyłącznie wynik prezentacji daty; 6631 prób bajtów x64 z atrapami nie testuje IL2CPP/GC/Unity/unwind. Zainstalowany do testu użytkownika, skuteczność runtime **NIEPOTWIERDZONA**; nie traktować jako sprawdzonej naprawy DLL.
- HELP ME, hasła/komendy zagadek, techniczne daty i MP4 zachowano. Próbki klatek i liczba przełożonych pól nie dowodzą kompletności spolszczenia; numer wydania bez RC również jej nie oznacza.
