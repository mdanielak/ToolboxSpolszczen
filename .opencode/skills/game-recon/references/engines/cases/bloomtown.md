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

## Uzupełnienie przeglądu: fonty i instalatory RC4–RC6 (2026-10-06)

Zakres: ten sam build Unity/Mono; referencyjny Steam build **20301980**, appID **2445990**. RC4–RC6 zmieniają instalator, nie 62 patche RC2. Według dokumentacji właściwa gra pozostaje RC2.
Przegląd odczytowy kodu, dokumentacji, zachowanych logów i próbki mother_default; bez nowej ekstrakcji, budowy, instalacji ani testu runtime. Poniższe wyniki prób pochodzą z zapisanych dowodów projektu.

### Warunki poprawnej naprawy bitmapowych fontów

- `tools/default_font.py` identyfikuje obiekt przez asset/pathID z `translation/default-font-targets.json`; wymaga statycznego mother_default, jednego lokalnego atlasu 256×256 i jednego mipmap level. Nie jest importerem dowolnego TMP_FontAsset.
- Przed zmianą mother_default zapis schematu porównywany jest z zachowanymi surowymi bajtami. Kod sprawdza także brak współdzielenia indeksu każdego z 14 zastępowanych glifów. Bez takiej kontroli edycja glifu mogłaby zmienić inny znak wskazujący ten sam indeks.
- Wolny obszar wyznaczany jest z sumy zajętych pikseli alfa i prostokątów wszystkich glifów, z marginesem 1 px. Sam przezroczysty fragment tekstury nie wystarcza do uznania miejsca za nieużywane.
- Przy zapisie Pillow → Unity odwracana jest oś Y prostokąta: `m_Y = image.height - y - height`. Metryki kopiowane z litery bazowej, BearingY powiększany o dodatek górny, BearingX pomniejszany o lewy nawis; advance pozostaje bazowy.
- Zapis atlasu: `set_image(..., target_format=4, mipmap_count=1)` — RGBA32 zamiast stratnego DXT5, bez podmiany materiału i wymiarów. Po otwarciu wyniku w nowym środowisku UnityPy porównywane są metryki i bajty wycinków **wszystkich** glifów mother_default, nie tylko 18 znaków PL.
- Dowód: `work/build-default-font.log` rejestruje poprawny odczyt; obejrzana `docs/font-mother_default-PL.png` pokazuje poprawę grubości przy zachowanych odrębnych małych/wielkich literach. Akceptacja użytkownika jest zapisana w `docs/FONT.md`; wygląd najnowszej instalacji w Unity: **NIEPOTWIERDZONE**.
- Dla P/p w mother_small sprawdzany jest dodatkowo wyzerowany rząd RGBA **poza** nowym prostokątem (`verify_small_font`). Komentarz kodu o pobieraniu marginesu przez TMP nie jest dowodem runtime; potwierdzone są pozostawione wcześniej piksele i późniejsze ich usunięcie.

### Powtarzalne wejścia narzędzi, nie polecenie uruchomienia

- Z katalogu projektu: `.venv/bin/python tools/localization.py extract` — odmawia nadpisania EN/PL; `.venv/bin/python tools/localization.py build` — import wyłącznie do `work/integrated/`, ponowny odczyt tekstów/fontów i przebudowa bundle/katalogu.
- `.venv/bin/python tools/build_rc6.py` buduje dystrybucję RC6 z istniejących patchy RC2. Nie zastępuje integracji nowych zmian przekładu.

### Instalator: potwierdzone zachowanie i granice

- Od RC4 zgoda na inny/nieznany build lub SHA źródła pozwala jedynie **spróbować** odtworzenia; nie znosi granic COPY ani SHA/rozmiaru wyniku. Nieznany bieżący stan różny od źródła i wyniku nadal blokuje zapis. To doprecyzowanie starszego opisu odmowy nieznanych źródeł powyżej.
- Próba RC4 opisana w `docs/PAKOWANIE.md`: symulowany build i dopisane nieużywane bajty DLL, 62 wyników/backupów/przywróceń zgodnych. Nie dowodzi kompatybilności rzeczywistego innego buildu ani niepatchowanych plików.
- RC5 automatycznie wybiera jedyną wykrytą grę; próba na kopii ze spacjami, kontrolowanym HOME/strukturą Steam Flatpak i `stdin=/dev/null` nie wymagała Enter. Nie był to test klienta Flatpak.
- Zgłoszenie użytkownika: RC5 długo czekał na Steam Deck z grą na SD. Komunikat obejmował również zapis, więc przyczyny nie ustalono. RC6 dodaje etap/plik/czas i heartbeat; nie wolno przedstawiać `fsync` jako udowodnionego źródła opóźnienia.
- `rc6_io_linux_amd64.go` grupuje utrwalanie przez `syncfs` po przygotowaniu plików, publikacji pierwszych backupów i podmianach. ABI syscall 306 ogranicza implementację do Linux/amd64; synchronizacja obejmuje też zapisy innych aplikacji na danym systemie plików.
- `work/install-rc6-copy-result.txt`: lokalnie instalacja 2,490 s, ponowienie 1,113 s, cofanie 2,016 s; 62 wyników/backupów/przywróceń zgodnych. Ponowienie zachowało inode/mtime/SHA 124 plików. **To nie pomiar SD ani dowód przyspieszenia względem RC5.**
- Po przerwanym RC5 zgłoszono pozostawiony `.bloomtown-pl-original.bak.bloomtown-pl.tmp`. Poprawiony RC6 usuwa wyłącznie dwie znane odmiany zwykłych plików tmp, po kontroli wszystkich źródeł/wyników i ponownym sprawdzeniu tożsamości/rozmiaru/mtime tmp. Nie usuwa pierwszego `.bak` ani symlinków.
- Kluczowe: **unlink zamiast obcięcia pliku** — tmp może być hard linkiem pierwszego backupu. `work/install-rc6-temp-recovery.txt` potwierdza próbę czterech sztucznych pozostałości, w tym hard linku: 62/62 wyników i backupów, istniejący backup niezmieniony; cofanie również poprawne. Nie symulowano fizycznej awarii zasilania.
- Korekta RC6 była wydana pod tą samą nazwą ZIP; wersja z obsługą tmp ma ZIP 6260123 B i SHA256 helpera `7fe9d57998cc19149d443fe2986507b764e15d6517fc2f53db8be8fd677d4b0e`. Sama etykieta „RC6” nie identyfikuje jednoznacznie testowanego wariantu.
- `flock` katalogu chroni tylko współpracujące instalatory RC6, nie stary RC5 ani grę. Nadal wymagane hard linki; brak transakcji całej paczki, automatycznego rollbacku i naprawy uszkodzonych źródeł/backupów. Windows nie otrzymał tych zmian Linuxa i pozostaje niewykonany w testach.
- Efekt na rzeczywistym Steam Deck/SD, heartbeat podczas rzeczywistego zastoju, odporność na utratę zasilania oraz runtime nowych fontów: **NIEPOTWIERDZONE**. Zgłoszenie problemu na urządzeniu nie jest potwierdzeniem jego naprawy.

## Narzędzia i granice dowodów

Python **3.12.3**, UnityPy **1.25.4**, Pillow **12.3.0**, lz4 **4.4.5**; analiza PE/IL: dnfile **0.18.0**, dncil **1.0.2**, pefile **2024.8.26**. Skrypty projektu: `localization.py`, `extra_text.py`, `bundle_patch.py`, `menu_bundles.py`, `menu_font.py`, `small_font.py`, `world_fonts.py`, `graphics_patch.py`, `build_package.py`, `apply_patch.py`.

Screens użytkownika potwierdzają wybrane polskie dialogi i wcześniejszą poprawę Ę, nie całą grę. Kalendarz pl-PL i zegar HH:mm sprawdzono tylko przez odczyt PE/IL; brak Mono/dotnet do wykonania poza grą. Brak testu najnowszej wersji w Unity, Windows/PowerShell i na rzeczywistym Steam Deck. Licencja fontów nieustalona; delta sama nie rozstrzyga praw dystrybucji. Ukończenie głównej tabeli nie oznacza kompletnego ani gotowego publicznie wydania.

## Przegląd EN↔PL i RC7 (2026-10-06)

**Sprawdzone (na kopiach, bez testu w grze):**
- Pełny przegląd stylu po przekładzie: partie tylko z wierszy różnych od EN (`work/review/ui_NN`, `dlg_NN`, 3 linie na wpis), czytane chunkami ok. 80 wpisów. Wyjście narzędzi ucina się przy ok. 10–11 tys. znaków, dlatego trzeba sprawdzać `wc -c` i zaczynać kolejny chunk od ostatniego widocznego wpisu.
- Poprawki jako JSON `[klucz, stary_fragment, nowy_fragment]` (`tools/review_fix.py`). Fragment musi wystąpić dokładnie raz w danym kluczu, a po nałożeniu działa ta sama kontrola placeholderów co przy imporcie. Ten sam klucz bywa w `txt_ids` i `cutscene_uid` (np. `MusicShop_schedule` z różnymi godzinami), więc fragment musi pasować do obu wystąpień albo trzeba go zawęzić.
- Tabele „Oryginał | Jest aktualnie | Nowa propozycja” generowane z JSON: stan „przed” odtwarzany wstecz z bieżącego PL. Dokument nie rozjeżdża się z danymi. Razem 9 partii, ~388 poprawek.
- Najczęstsze klasy błędów po przekładzie maszynowym: kalki („Spędźmy razem czas”, „Nie ma spokoju dla grzeszników”), nadmiar zaimków dzierżawczych, zwroty grzecznościowe zależne od relacji postaci (pan/pani/panie, ojciec vs pastor), radio „odbiór” zamiast „zgłoś się”, rodzaj gramatyczny w grupie mieszanej, rozjazd nazw NPC (`extra-text`) i placeholderów TMP z dialogami.
- ID `*_<Mówca>_TextNN` nie zawsze wskazuje mówcę; płeć i relację oceniać z kontekstu.
- RC7: `localization.py build` (~5 min) → `build_package.py` → `build_rc7.py`. RC7 bierze payload z `package/payload`, a nie z RC2, i odtwarza każdy patch z oryginału do SHA z integracji. Zmiana tekstu i TMP dotknęła 6 z 62 plików (data.unity3d, catalog.json, battlescene, central_district, city_district, scenestech). Jeden install/uninstall z ZIP na kopii ze sztucznym appmanifestem: 62/62.

**NIEPOTWIERDZONE:** wygląd i działanie RC7 w grze, na Steam Decku i w Windows. Właściwa gra nadal ma RC2.
