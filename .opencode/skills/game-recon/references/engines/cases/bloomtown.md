# Bloomtown: A Different Story — Unity / Mono

Stan wiedzy: 2026-10-06. Windows x64 uruchamiany przez Proton; Unity **2022.3.30f1**, Addressables **1.21.21**, build GUID `ccfadc739c03498e8c2e0bd1429670f6`. Dowody: UnityPlayer.dll, Managed/Assembly-CSharp.dll, nagłówki UnityFS i zasoby Addressables. 879 bundle. Wyniki dotyczą tego buildu, nie każdej wersji gry.

## Tekst: co działało

- Główna tabela w `data.unity3d` → `resources.assets/1130`, MonoBehaviour LocalizationManager. Zachowano bazowy nagłówek; dalej `id`, tablice stringów `txt_ids`, `txts`, `cutscene_uid`, `cutscene_txts`, tablica bajtów `cutscene_priorities`. String: długość bajtów int32 LE, UTF-8, wyrównanie do 4. Własny kodek odtworzył EN identycznie bajtowo; import PL ponownie odczytany i porównany. Zakres: 3142 UI/opisy + 13526 dialogów, JSON EN/PL; PL zastępuje **English (`en`)**.
- Okrojony typetree głównych MonoBehaviour nie opisywał pełnych danych. `read(check_read=False)` pozwalał rozpoznać nagłówek/MonoScript, ale nie był bezpiecznym importerem całego obiektu. Dla dodatkowych LocalizedName/LocalizedText/TMP użyto schematów tej samej klasy z bundle tego buildu, każdorazowo z identycznym round-trip przed zmianą. Zlokalizowano sloty po pliku, serialized file, pathID i ścieżce pola; nie podmieniano wszystkich stringów globalnie.
- Główna tabela nie obejmuje całej gry: dodatkowe lokalizowane nazwy, domyślne TMP, EULA, tekst w grafikach i literały DLL. Wpis TMP może być nadpisywanym szablonem. Dwa brakujące klucze runtime `sale`/`buying` dodano do kopii tabeli; nie zmieniano wzorca EN. Przegląd grafik świata i literałów kodu pozostaje otwarty.

## Import UnityFS / Addressables

Budowa na kopiach z hashami oryginałów lub pierwszych backupów. Zachowanie identycznych skompresowanych bloków UnityFS i kompresowanie tylko nowych fragmentów LZ4 ograniczyło rozmiar delty COPY/ADD. Narzędzie jest ograniczone do odczytanego formatu v8 / 2022.3.30f1.

Po zmianie bundle przeliczano `m_Crc` jako CRC32 połączonych nieskompresowanych bloków oraz `m_BundleSize` w `catalog.json`. Algorytm najpierw odtworzył oryginalne wartości. W tym katalogu opcje siedzą w JSON UTF-16LE wewnątrz base64 `m_ExtraDataString`; zmiana długości wymaga korekty offsetów w `m_EntryDataString`. Ponowny odczyt zgodny; CRC nie wyłączano. Nie przenosić tego układu binarnego na inne wersje bez rozpoznania.

## Fonty: niepowodzenia, przyczyny, rozwiązania

| Problem i dowód | Rozwiązanie i zakres potwierdzenia |
|---|---|
| Polski znak obecny w Dhint był cieńszy już w jego atlasie; sama character table nie wykrywała jakości. Globalny fallback dodatkowo mieszał kroje w niepełnych fontach. | Zbudowano glify z liter/akcentów lokalnego bitmapowego atlasu, zapisując tabele, metryki i RGBA32. Odczyt pikseli po zapisie poprawny. Użytkownik potwierdził poprawę Ę po uzupełnieniu mother_small. |
| Poprawka Dhint tylko w data.unity3d nie zmieniła wskazanego menu. | PPtr etykiet wskazywały oddzielne kopie w Addressables. Poprawiono także titlescreen, scenestech i battlescene; sprawdzono zapis. Nazwa kroju nie identyfikuje jednego obiektu w całej grze. |
| Generator grafiki nadal rysował stare, cienkie Ś mimo zmiany fontu. | W użytej UnityPy 1.25.4 ponowne `read_typetree()`/`read()` tego ObjectReader czytało pierwotny strumień po zapisie zmian. Przekazanie rendererowi zmienionych tabel i obrazu bez ponownego odczytu usunęło błąd narzędzia. Próbka grafiki ma pełne Ś; nie jest screenshotem Unity. |
| Skrócenie prostokąta i metryk P/p nie dało oczekiwanego efektu na screenie. Odczyt zainstalowanych zasobów potwierdził pozostawiony rząd RGBA nad nowym prostokątem. | Fizycznie usunięto rząd także w teksturze i sprawdzono margines, nie tylko crop. Zasoby poprawione; wygląd P/p nadal czeka na test. Pobieranie marginesu przez renderer pozostaje hipotezą, nie ustaloną przyczyną runtime. |
| `mother` i `mother_bubble` nie miały 14 z 18 polskich liter; etykiety wskazane przez screeny rzeczywiście używały tych fontów. | Uzupełniono 7 kopii mother i 5 mother_bubble w 10 plikach; Ć/Ó i wcześniejsze glify zachowane. 18 znaków odczytano w każdym atlasie i obejrzano próbki. Zainstalowano, lecz efekt w grze niepotwierdzony; całkowitego znikania Ś nie wyjaśniono śledzeniem renderera. |

### Uzupełnienie po RC2: obecny glif również może być wadliwy

- Screen z „Znajdź burgera”, „Świat pełen możliwości”, „ZAJĘCIA”: TMP 15250/15449 i 15000 w scenestech wskazują sharedAssets/273 `mother_default`, nie mother/mother_bubble. W oryginalnym atlasie 14 liter `ąęłńśźżĄĘŁŃŚŹŻ` ma cieńsze kreski i inne proporcje: ź 4 px/advance 5 wobec z 6/7; Ę 5/6 wobec E 6/7. **To lokalne glify, nie problem brakującego znaku/fallbacku.**
- Zbudowano je z miejscowych liter bazowych i akcentu Ó we wszystkich **4 kopiach mother_default** (resources, titlescreen, scenestech, battlescene). Zachowano poprawne ć/Ć/ó/Ó, advance bazowych liter, pozostałe znaki i materiały. Ponowny odczyt metryk/pikseli wszystkich glifów poprawny; użytkownik zaakceptował próbkę, nie screenshot najnowszej instalacji.
- Na prośbę użytkownika kropkę Ż/ż w **5 kopiach mother_bubble** obniżono o 1 px. Zmniejszenie dodatku nad Z 3→2 px wraz z BearingY zachowuje położenie Z względem baseline i advance; Ż/ż współdzielą glif. Zostaje 1 pusty rząd nad Z. Próbka zaakceptowana, zapis sprawdzony; efekt w Unity nadal wymaga oceny.
- Lekcja: oddziel brak znaku od złej grubości, metryk i rozmieszczenia akcentu. Naprawiaj zidentyfikowane kopie kroju, nie pojedynczy napis. Akceptacja próbki atlasu nie zamyka kontroli wyglądu w grze.

To fonty statyczne. Lokalny patch bitmapy nie jest uniwersalną metodą dla atlasów SDF. TTF ani globalny fallback nie stanowią dowodu poprawności stylu, materiałów i masek wszystkich ekranów.

## Paczka i instalacja

Gzip COPY/ADD z rozmiarami i SHA256 źródła/wyniku; bez pełnych archiwów/EXE gry. Linux do RC2: Python standard library; od RC3: dołączony statyczny program Go. Windows: osobna implementacja PowerShell, bez Pythona. Przed zapisem instalator odtwarza wszystkie znalezione patche, odrzuca nieznany stan zasobu, zachowuje pierwszy backup i przygotowuje pliki tymczasowe. Aktualizacja: cofnięcie starszej paczki jej zachowanym instalatorem, potem instalacja nowej. Nie budować delty względem już spolszczonych zasobów.

**Wykonano:** RC2 (ZIP 5174207 B) install/uninstall na kopii ze spacjami oraz rzeczywista instalacja po sprawdzeniu procesów, poprzednich zasobów/backupów i nowych patchy: 62/62 wyników i pierwszych backupów zgodne, zapisy gry nietknięte. Do cofania aktualnej gry zachowano `work/package-installed-rc2/`, nie starszy screens04. RC1 pozostaje historyczne.

**RC3 bez systemowego Pythona:** ZIP 6089293 B, wszystkie 62 patche identyczne bajtowo z RC2; nie reinstalowano gry. `tools/rc3_installer.go` używa biblioteki standardowej (gzip, SHA256, odtwarzanie BTPLD001/COPY/ADD). Go 1.27.1 pobrane z go.dev do izolowanego `.venv/toolchains` po sprawdzeniu opublikowanego SHA256; kompilacja `CGO_ENABLED=0 GOOS=linux GOARCH=amd64 GOAMD64=v1`, bez modułów zewnętrznych. `file`/`readelf` potwierdziły statyczny ELF bez dynamicznego loadera. Python i Go są narzędziami budowy autora, nie wymaganiami instalacji. Windows pozostaje przy systemowym PowerShell 5.1+.

**Potwierdzone w RC3:** jeden install/uninstall z ZIP na świeżej kopii ze spacjami, z PATH zawierającym tylko sh/dirname/uname/chmod (Python/python3/Go niedostępne): 62/62 wyników zgodnych z RC2, nowych pierwszych backupów i przywróconych oryginałów. Wrapper nadał helperowi bit wykonywalny utracony przy rozpakowaniu. To kontrolowana próba z ograniczonym PATH na Linuxie, **nie test systemu po odinstalowaniu Pythona ani rzeczywistego Steam Deck**. Źródła helpera i licencję Go dołączono do `InstallerSource/`; w ZIP nie ma skryptów `.py`.

**Lekcja dystrybucji:** wymagania narzędzi budujących nie muszą być wymaganiami odbiorcy. Sprawdzaj osobno architekturę, linkowanie, wrappery po rozpakowaniu i zgodność zasobów. Sam statyczny ELF nie potwierdza wszystkich dystrybucji/Steam Deck; zmiana instalatora bez zmiany patchy nie wymaga aktualizacji gry. `tools/build_rc3.py`, źródło helpera i szablony zapisano w repo projektu (commit `68a993f`), ZIP i toolchain są generowane/ignorowane.

**Ograniczenia ujawnione przeglądem kodu, nie testem awarii:** starszy Python i bieżący PowerShell odkrywają patche z katalogu bez niezależnej listy kompletu. RC3 Linux porównuje komplet ścieżek z listą skompilowaną w programie; źródło i wynik weryfikuje przez hashe w patchu. Pierwszy backup zapisuje do pliku tymczasowego, wykonuje Sync i publikuje twardym dowiązaniem bez nadpisania istniejącego. Wymaga to systemu plików z twardymi dowiązaniami (np. ext4/btrfs; FAT/exFAT nieobsługiwane). Nie testowano usuwania patchy ani awarii. Nadal brak transakcji całej paczki, automatycznego rollbacku, gwarancji trwałości całej operacji po utracie zasilania i wbudowanej kontroli procesów gry. Nie utożsamiać preflightu/Sync/pojedynczych rename z pełną atomowością. Skrypt partii nadpisuje nagłówek POSTEP ze starszego szablonu — nadal wymaga poprawki przed kolejną partią.

## Narzędzia i granice dowodów

Python **3.12.3**, UnityPy **1.25.4**, Pillow **12.3.0**, lz4 **4.4.5**; analiza PE/IL: dnfile **0.18.0**, dncil **1.0.2**, pefile **2024.8.26**. Skrypty projektu: `localization.py`, `extra_text.py`, `bundle_patch.py`, `menu_bundles.py`, `menu_font.py`, `small_font.py`, `world_fonts.py`, `graphics_patch.py`, `build_package.py`, `apply_patch.py`.

Screens użytkownika potwierdzają wybrane polskie dialogi i wcześniejszą poprawę Ę, nie całą grę. Kalendarz pl-PL i zegar HH:mm sprawdzono tylko przez odczyt PE/IL; brak Mono/dotnet do wykonania poza grą. Brak testu najnowszej wersji w Unity, Windows/PowerShell i na rzeczywistym Steam Deck. Licencja fontów nieustalona; delta sama nie rozstrzyga praw dystrybucji. Ukończenie głównej tabeli nie oznacza kompletnego ani gotowego publicznie wydania.
