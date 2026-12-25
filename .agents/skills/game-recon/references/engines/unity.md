# unity

Przypadki poniżej opisują historyczne rozwiązania techniczne i dawne decyzje konkretnych projektów. Wzmianki o licencjach historycznych fontów **nie są nowym etapem audytu prawnego**: w bieżących projektach zgodę na prace lokalizacyjne traktuj jako udzieloną, zgodnie z `fontpl-v2` i `orchestrator`. Wykonuj poprawki polskich glifów zamiast ponawiać pytania o dokumenty.

## SIMULACRA 2 — pojemność atlasu a zgodność kroju (2026-10-15)

Dowody i ograniczenia: [cases/simulacra2.md](cases/simulacra2.md), Unity 2019.2.17f1 / IL2CPP / Windows x64, test użytkownika przez lokalną instalację Steam; UnityPy 1.25.4. Nie przenosić offsetów ani gwarancji runtime na inne buildy.

- **Usunięcie kwadratów nie oznacza dopasowania fontu.** Rozszerzenie dynamicznych atlasów Liberation Sans do 2048² usunęło braki na pokazanych ekranach RC3, ale Ź/Ł w statycznym Open Sans Bold nadal pochodziły z obcego fallbacku. PPtr etykiety i tablice fontu pozwoliły rozdzielić pojemność od mieszania krojów.
- **Zgodne źródło + miejsce na glify, nie rozciąganie liter.** RC4 podłączyło sześć oryginalnych licencjonowanych TTF do siedmiu TMP, włączyło Dynamic i rozszerzyło atlasy bez resamplingu SDF; zachowano metryki, poprawiono materiały i dodano rozłączne freeRects. Wszystkie 2058 mapowań zgodne, advance różnił się najwyżej o 1/128 px. Użytkownik potwierdził poprawkę wskazanego menu i grafiki, nie wszystkich fontów. Legacy Credit z niezgodnymi indeksami pozostawiono bez zmian; późniejszy Suez ma tylko kontrolę offline i akceptację próbki.
- **Źródło tekstu runtime jest ważniejsze niż zapisany TMP.** „Pełna” była nadpisywana przez `text20` z JSON; datę nadpisywał `DateStringSet.Update`. Wspólne `en-US` obsługiwało też parsery poczty/galerii — globalna zamiana kultury nie jest bezpieczną korektą wyglądu. Eksperyment zmieniający samą prezentację daty pozostaje NIEPOTWIERDZONY w grze.

## Sprawdzone lekcje — Bloomtown (2026-10-06)

Szczegóły i zakres potwierdzenia: [cases/bloomtown.md](cases/bloomtown.md). To obserwacje z Unity 2022.3.30f1 / Mono / Addressables 1.21.21, nie gwarancje dla wszystkich buildów.

- **Najpierw round-trip bez zmiany tekstu.** Okrojony typetree MonoBehaviour może pozwalać na odczyt nagłówka, lecz nie odtwarzać całego obiektu. Schemat tej samej klasy z bundle danego buildu wykorzystuj dopiero po potwierdzeniu zgodności bajtowej. Dla własnego kodeka zachowuj nagłówek, kolejność, ID, długości UTF-8 i wyrównanie; po imporcie otwórz zapisany plik ponownie.
- **Zapis UnityPy i odczyt tego samego ObjectReader to nie zawsze odczyt nowego stanu.** W 1.25.4 opisany przypadek renderował stare glify po save_typetree. Między etapami przekazuj aktualne tabele/obraz albo otwórz zapisany zasób w nowym środowisku. Sprawdzenie tekstury wynikowej nie wykryje samo, że generator użył niewłaściwego źródła.
- **Font identyfikuj po PPtr konkretnej etykiety, nie nazwie.** Ten sam krój może mieć niezależne kopie w głównych zasobach i scenach Addressables. Sprawdzaj character → glyph → atlas, metryki, piksele i próbkę ąćęłńóśźż ĄĆĘŁŃÓŚŹŻ. Obecność znaków nie dowodzi zgodnej grubości. Fallback może mieszać kroje.
- **Przy zmianie prostokąta glifu obejrzyj też otoczenie w atlasie.** W Bloomtown sama zmiana metryk zostawiła stary rząd pikseli; crop go ukrywał. Nie wyciągaj z próbki atlasu wniosku o działaniu masek, materiałów lub renderera Unity. Ręczna poprawka bitmapy nie jest przepisem na SDF.
- **Zmiana bundle może wymagać aktualizacji katalogu Addressables.** W badanym buildzie potwierdzono CRC nieskompresowanych bloków, rozmiary i offsety sekcji binarnych po zmianie długości JSON. Najpierw odtwórz wartości oryginału, potem popraw metadane; nie wyłączaj CRC w zastępstwie rozpoznania formatu.
- **Delty buduj względem zweryfikowanych oryginałów.** Zachowanie niezmienionych skompresowanych bloków ograniczyło patch. Rozdzielaj aktualną integrację, zainstalowaną paczkę i archiwalne wydanie; zachowuj właściwy instalator do cofnięcia oraz pierwsze backupy.
- **Uczciwy zakres instalatora:** udany cykl na kopii potwierdza tylko sprawdzoną platformę i komplet plików. Preflight nie jest transakcją całej paczki; lista patchy odkryta z katalogu sama nie dowodzi kompletności payloadu. Windows, Steam Deck i wygląd w Unity wymagają osobnych potwierdzeń.
- **Font może zawierać komplet PL, ale mieć wadliwe proporcje.** W mother_default 14 obecnych liter było cieńszych; ź miało 4 px wobec z 6 px. Naprawa czterech kopii z lokalnych baz, z zachowaniem poprawnych ć/Ć/ó/Ó, przeszła odczyt i akceptację próbki. Obniżenie kropki Ż w mother_bubble wymagało zgodnej zmiany dodatku i BearingY, żeby nie przesunąć Z. To nie dowodzi wyglądu w Unity.
- **Oddziel zależności autora od odbiorcy.** RC3 ma te same patche co RC2, ale Linux używa statycznego helpera Go (CGO=0, amd64), bez systemowego Pythona; Windows już używał PowerShella. Install/uninstall z ZIP przy PATH bez Pythona potwierdził 62 wyniki/backupy/przywrócenia. Nie jest to test rzeczywistego Steam Deck. Dołącz źródło/licencję runtime i sprawdź bit wykonywalny po rozpakowaniu; statyczne linkowanie nie zastępuje testu platformy.
- **Zabezpieczenia opisuj per wersja/platforma.** RC3 Linux ma skompilowany komplet ścieżek i publikację ukończonego backupu przez hard link; wcześniejszy Python/Windows tego nie mają. Hard link wymaga odpowiedniego systemu plików. Nie deklaruj transakcji całej paczki ani odporności na awarie na podstawie zwykłego cyklu instalacja/cofnięcie.
- **Główna tabela nie oznacza całego tekstu.** Osobno rozpoznaj lokalizowane pola w bundle, TMP nadpisywane w runtime, grafiki i literały kodu. Przykładowy literał DLL lub obecny kod języka nie dowodzi działania nowego slotu językowego.

## Dodatkowe warunki sprawdzone w Bloomtown RC2–RC6

- **Bitmapowy TMP: przezroczystość nie oznacza wolnego miejsca.** W naprawie mother_default (Unity 2022.3.30f1, UnityPy 1.25.4) zajętość atlasu uwzględnia zarówno alfa, jak i wszystkie prostokąty glifów oraz margines. Przed zastąpieniem glifu sprawdzane jest współdzielenie indeksu przez inne znaki. Zapis RGBA32 z kontrolą osi Y i ponownym porównaniem metryk/pikseli wszystkich glifów chroni także znaki spoza PL. Dotyczy statycznej bitmapy 256×256/1 mipmap, nie ogólnej regeneracji SDF; wygląd najnowszej poprawki w Unity pozostaje NIEPOTWIERDZONY.
- **Pozostały tmp może być hard linkiem backupu.** Linux/amd64 RC6 usuwa tylko znane zwykłe pliki robocze po preflight całej paczki i ponownym sprawdzeniu ich stanu; używa unlink, nie obcięcia wspólnego inode. Próba sztucznych pozostałości zachowała pierwszy backup i poprawnie odtworzyła/cofnęła 62 zasoby. Nie jest to dowód odporności na awarię zasilania; flock RC6 nie chroni przed starym RC5 ani grą.
- **Pomiar lokalny nie diagnozuje karty SD.** RC6 dodał postęp per etap i grupowanie syncfs (Linux/amd64); lokalny cykl i ponowienie bez zapisów przeszły, lecz poprawa czasu na Steam Deck jest NIEPOTWIERDZONA. Nie przypisuj długiego oczekiwania fsync bez pomiaru etapu; syncfs może czekać także na inne programy. Identyfikuj badany wariant hashem, jeśli pod tą samą nazwą RC przebudowano helper.

## Curious Expedition 2 — Addressables i fallback TMP SDF w resources.assets (2026-11-08)

Szczegóły: [cases/curious-expedition-2.md](cases/curious-expedition-2.md), Unity 2020.3.14f1 / IL2CPP x64 / Steam / Windows + Steam Deck.

- **Addressables bez CRC:** Bundle `872221cd279792b7be5ef2da8bc5036a.bundle` w `StreamingAssets/aa` przechowuje pliki językowe CSV (`official.csv`, `ui.csv`, `entities.csv` — 9 966 wierszy). Czysta podmiana TextAssetów przez UnityPy w slocie angielskim działa bez naruszania pozostałych języków i bez konieczności ruszania kodu binarnego gry.
- **Wstrzyknięcie dynamicznego fallbacku bez zmiany rozmiaru pliku:** Europejskie statyczne atlasy TMP SDF w `resources.assets` miały tylko 5/18 znaków PL. Zamiast przebudowywać atlasy, wykorzystano obecny w grze natywny obiekt `LiberationSans SDF - Fallback` (pid 10455, tryb DYNAMIC z kompletem 18/18 PL w TTF). Podmiana jednego zduplikowanego/nieużywanego slotu azjatyckiego w `m_FallbackFontAssetTable` fontów bazowych na pid 10455 (ta sama długość bajtowa) włącza generowanie brakujących glifów SDF w runtime w całej grze.

## Preferencja pakowania toolboxa (2026-10-19)

Dla nowego spolszczenia Unity najpierw rozważ BepInEx portable: niezależny plugin, zasoby PL i loader do rozpakowania w folderze gry. Mono i IL2CPP wymagają różnych loaderów i hooków; Windows pod Protonem wymaga odpowiedniego bootstrapu. Nie podmieniaj całej gry, jeśli plugin runtime może wstrzyknąć teksty i fonty. Jeśli potrzeba patchowania serializowanych assetów i nie ma sprawdzonego sposobu dostępu w runtime, zastosuj delta lub istniejący bezpieczny copy-installer; zapisz dlaczego. Szczegóły `package/references/bepinex-portable.md`. Ten wybór jest polityką pakowania, nie potwierdzeniem kompatybilności konkretnej gry.

## Rozpoznanie

### Lil' Guardsman — Unity 2021.3.29f1 / Mono, Windows x64 Steam przez Proton (2026-10-13)

Dowody i ograniczenia: [cases/lil-guardsman.md](cases/lil-guardsman.md). W tym buildzie aktywne TMP menu/dialogów miały niepełne tablice PL, a osadzone źródła ABeeZee i Boogaloo tylko 6/18 lub 8/18 liter, mimo fallbacku Noto Sans 18/18. Poprawka na kopiach dopisała brakujące kontury CFF/TTF, zachowała stare indeksy/metryki i sprawdziła 411 mapowań TMP→źródło; włączyła MultiAtlas także w odrębnej kopii Boogaloo z głównych assets, którą pierwsza próba pominęła. Użytkownik zaakceptował podgląd Pillow ze źródeł po ponownym odczycie, **nie rendering w Unity**. Zainstalowane RC1 przeszło porównanie hashy 113 plików i kopii stanu, lecz gry nie uruchomiono: SDF, UI i wygląd fontów w runtime **NIEPOTWIERDZONE**. Wniosek przenośny: prześledź PPtr etykiety aż do źródła i wszystkie jego kopie, zachowaj dawne mapowania, otwórz wynik ponownie; sama obecność fallbacku ani poprawny podgląd OTF nie potwierdzają TMP.

#### Lil' Guardsman — dodatkowe dowody z 2026-10-14

Ten sam build 14059021 / Unity 2021.3.29f1, UnityPy 1.25.4; szczegóły w istniejącym przypadku gry. Poniższe kontrole nie potwierdzają renderowania nowej poprawki w Unity.

- **Działające źródła głównych fontów nie pokrywają krojów specjalnych.** Screenshoty użytkownika z RC4 pokazały obce „ó” i „Ś”. PPtr nagłówka/cienia dekretu prowadziły do Kingthings Light (0/18 PL), etykiet ocen do Elektry (4/18); dodatkowy audyt Regular wykazał brak ś/Ś, Italic 0/18. Sprawdzaj cały zestaw PL i interpunkcję w konkretnym kroju, nie tylko litery widoczne na screenie.
- **Licencja może wykluczyć rozszerzanie oryginalnego fontu.** Zapis Kingthings o niemodyfikowaniu TTF i brak wyraźnej licencji na pochodną Elektry skłoniły do wyboru OFL, nie obchodzenia ograniczeń. Almendra i statyczne Doto pod nową nazwą dodano jako osobne Font; świeży odczyt potwierdził 18/18 PL, zachowanie starych źródeł i zmianę tylko wskazanych obiektów. Pełne licencje należy jawnie dołączyć przez generator paczki.
- **Wymiana kroju to nie dopisanie znaków z zachowaniem indeksów.** W próbce 0.2.0-rc1 nowe źródła dostały nowe metryki, a dwa stare cache TMP/atlasy wyczyszczono według IL metod resetu tego buildu i ustawiono Dynamic/MultiAtlas. Potwierdzono spójny zapis, nie runtime: puste atlasy wymagają wygenerowania przez Unity. Nie traktować tej metody jako potwierdzonej naprawy SDF bez wyniku testu gry; akceptacja Pillow i instalacja 115/115 plików nim nie są.
- **Nazwa na ekranie może nie pochodzić z tabel ani z domyślnego m_text.** IL wyników odczytuje wspólne `LilCharacter::DisplayName`; poprawienie samego prefabu nie usuwa źródła `Mrs. Abernathy`. Zmiana pola na `Pani Abernathy` wymagała zgody na wszystkie języki; zachowano identyfikatory i techniczny placeholder. Statyczny odczyt i świeże porównanie zasobów potwierdzają zakres zmiany, nie jej wyświetlenie po aktualizacji.

### Beacon Pines — Unity 2021.3.45f2 / Mono, Windows x64 Steam (2026-10-12)

Szczegóły, źródła i granice testu: [cases/beacon-pines.md](cases/beacon-pines.md). W tym buildzie TTF obecne w zasobach miały polskie znaki, lecz tablice aktywnych fontów TMP ich nie miały; zrzuty użytkownika pokazały kwadraty. Podłączenie istniejącego źródła Merriweather i MultiAtlas do wybranych TMP zadziałało w **częściowej próbce według użytkownika**, nie dowodzi kompletnego pokrycia. Oddzielna Neucha 24698 miała 0/18 PL w statycznym atlasie i NULL źródła; oryginalny TTF miał tylko ó/Ó. RC9 rozszerza na kopii Neuchę o 16 liter z zachowaniem starych indeksów/metryk, podłącza nowy Font i Dynamic/MultiAtlas do jednego wspólnego TMP dla 291 odnalezionych dymków. Błędny kierunek konturu ł/Ł wywoływał jasne wycięcia w podglądzie; skorygowano kierunek/overlap. Użytkownik zaakceptował podgląd TTF, a ZIP sprawdzono offline; **generowania glifów w Unity nie sprawdzono, RC9 nie zainstalowano**. PPtr konkretnej etykiety, zgodność atlas–TTF i ponowny odczyt pliku po UnityPy 1.25.4 są kluczowe; nie przenosić offsetów ani metody na inne buildy.

#### Beacon Pines — port BepInEx, dodatkowe dowody offline (2026-10-14)

Warunki: Unity 2021.3.45f2 / Mono / Windows x64, TMP z faktycznych DLL Steam, BepInEx 5.4.23.5. Szczegóły w istniejącym przypadku gry. Późniejszy odczyt opisany w projekcie wskazał zainstalowane RC9/v0.9.0, więc stan „RC9 nie zainstalowano” powyżej jest historyczny; nadal brak testu nowej Neuchy w Unity.

- **Kompiluj przeciw API konkretnego gracza Unity, nie założeniom o pełnym SDK.** W tym buildzie brakowało m.in. GUI.Button i settera Canvas.renderMode; sourceFontFile oraz część FontEngine nie były publiczne. Panel na istniejącym canvasie i refleksja do rozpoznanych sygnatur rozwiązały błędy kompilacji. Działanie tych wywołań w Unity pozostaje NIEPOTWIERDZONE — nie jest to uniwersalny przepis naprawy fontów.
- **Port zaakceptowanego źródła fontu kontroluj bajtowo.** Neucha PL w pluginie jest identyczna z TTF odczytanym z pinowanej paczki assetowej; sprawdzono 18/18 PL oraz interpunkcję, zachowano OFL/NOTICE. Nowy sposób wczytania i dodatkowy atlas są odrębną, nietestowaną warstwą; wcześniejsza akceptacja Pillow nie przechodzi automatycznie na BepInEx.
- **Walidator musi respektować semantykę źródła.** Protobuf pomija puste listy; choiceNameAlt ma fallback do choiceName; kilka TextAsset może mieć identyczną treść. W Beacon Pines poprawiono te założenia, uzyskując 481 obiektów/476 treści i zgodne PL. Dedup bez kontroli wynikowego przekładu mógłby ukryć konflikt.
- **Rozdziel integralność danych od zgodności runtime/sklepu.** 3386 asercji syntetycznych i dokładna rekonstrukcja ośmiu tekstur BC7 potwierdziły port danych, nie parser gry, Harmony, FontEngine ani GPU. Usunięcie globalnego SHA buildu nie potwierdza Epic/GOG; kontrola treści skryptu może nadal odrzucić inne serializacje. Makiety wcześniejszego instalatora Linux nie potwierdzają nowego PS1.

### Party Hard — Unity 5.4.1f1 / Mono, Linux Steam (2026-10-12)

Szczegóły i granice dowodów: [cases/party-hard.md](cases/party-hard.md). W tym buildzie `fc-query` i próbka Pillow potwierdziły 18 PL liter w osadzonych TTF, lecz sześć z siedmiu deskryptorów **BMFont** z atlasami nie ma kompletu PL. Bez PPtr etykiet nie wiadomo, których fontów używa konkretne UI; UnityPy 1.25.4 nie odczytał wymaganych typetree MonoBehaviour. Screen użytkownika z RC3 pokazuje działanie części znaków PL na jednym ekranie, nie pokrycie wszystkich fontów ani poprawę po późniejszych zmianach. **Nie wykonano poprawki fontu**: najpierw ustalić etykieta → deskryptor/atlas, potem testować ewentualny patch na kopii i w grze. W tym samym projekcie XML `<Objective>` nie wystarczył do zmiany celu: osobny literał DLL wymagał odrębnej podmiany na kopii; efekt późniejszej zmiany w runtime niepotwierdzony. Odrębny Windows GOG dał nieznany SHA wyniku delty mimo akceptacji źródła — pominięcie SHA wyniku w trybie FORCE nie dowodzi zgodności buildu.

Rozpoznanie: UnityPlayer.dll, *_Data, globalgamemanagers. Managed/ sugeruje Mono; GameAssembly.dll i il2cpp_data sugerują IL2CPP. Najpierw sprawdź zewnętrzne lokalizacje, StreamingAssets i Addressables. UnityPy/AssetRipper mogą pomóc w analizie, ale nie każdy eksport daje poprawny round-trip. Dla TextMeshPro sprawdź character table, glyph table, atlas i fallback. TTF z polskimi znakami nie wystarcza. BepInEx jest opcją zależną od builda/runtime/platformy, nie domyślnym wymaganiem.

## Slender Threads — źródła TTF przy dynamicznym TMP (2026-10-17)

Dowody i ograniczenia: [cases/slender-threads.md](cases/slender-threads.md), Unity 6000.0.59f2 / Mono / natywny Linux x86_64, Steam build 20800024; UnityPy 1.25.4. RC2 zainstalowano, ale nie przeprowadzono pełnego testu fontów w grze.

- **Rozdziel tablicę TMP od osadzonego TTF.** Menu i część dokumentów miały źródła 18/18 PL przy częściowej zapisanej tablicy atlasu Dynamic/MultiAtlas; Rock Salt i Walter Turncoat miały tylko 4/18 w osadzonych źródłach. PPtr etykieta → TMP → m_SourceFontFile pozwolił naprawić właściwe dwie kopie, bez automatycznej wymiany kroju lub wniosku z samej obecności TTF.
- **Minimalna poprawka konturów, nie reset SDF.** Dla tych dwóch licencjonowanych TTF dopisano 14 brakujących znaków na końcu, z własnych konturów, zachowując stare glyph order/cmap/metryki i 168 mapowań TMP; w wynikowych assets zmieniono wyłącznie m_FontData. Ponowny odczyt i zaakceptowany podgląd Pillow potwierdzają dane offline, **nie** generowanie SDF ani wygląd w Unity.
- **Round-trip musi mieć niezależny punkt odniesienia.** W schematach MonoBehaviour dla tego buildu pominięty align4 po m_Enabled dawał fałszywie sensowny bajtowy round-trip przy błędnym PPtr. Porównuj nagłówek z wbudowanym typetree, nie zapisuj niepełnych struktur i otwieraj wynik w nowym środowisku UnityPy.


## Anvil Saga — starszy dynamiczny TMP (2026-10-14)

Zakres i dowody: [cases/anvil-saga.md](cases/anvil-saga.md), Unity 2019.2.10f1 / Mono / Windows x64, build 14009463; UnityPy 1.25.4. To kontrole konkretnego buildu, nie potwierdzenie renderowania w Unity.

- **Pojemność dynamicznego atlasu to osobny problem od pokrycia TTF.** AlphaPixels ma 18/18 PL w źródle i 0/18 w zapisanych tablicach trzech dynamicznych TMP; najmniejszy atlas 1024² był niemal pełny. W tej wersji rozpoznano FontEngine + freeRects/usedRects, nie zakładano dostępności MultiAtlas z nowszych TMP. Nakładających się freeRects nie sumować jako wolnej powierzchni.
- **Rozszerzenie bez resamplingu zachowuje stare glify.** Na kopii Alpha8 1024→2048 zachowano współrzędne i bajty starych pikseli; dodano rozłączne wolne obszary, poprawiono wymiary fontu i jedynego materiału. Ponowny odczyt potwierdził dokładnie 3 zmienione obiekty spośród 1462, niezmienność tablic, metryk i reszty zasobów. Nie zapisano niepełnego typetree, lecz rozpoznany prefiks i niezmieniony ogon. To dowód spójności poprawki pojemności, **nie dowód dynamicznego wygenerowania/renderowania PL**.
- **Nie naprawiaj zastanego stanu fontów z domysłu.** Zachowano 83 dawne rozbieżności znak→indeks po osobnym sprawdzeniu braku kolizji indeksów PL; pozostawiono osiem zastanych NULL w driverze ChristmasScene i oddzielny font koreańskich credits. Podgląd Pillow zaakceptowany przez użytkownika nie potwierdza SDF, a ogólna deklaracja testu Linux/Deck bez zakresu nie potwierdza wszystkich fontów/ekranów.


## TOEM — IL2CPP, I2 Localization, pułapka pełnego zapisu UnityPy (2026-10-22)

**Aktualizacja 2026-10-24:** [cases/toem.md](cases/toem.md) zawiera potwierdzone
przez użytkownika RC6 Windows/Proton (copy-installer, nie BepInEx). Poniższe
opisy z 2026-10-22 są historią; stary plugin nie ma potwierdzenia runtime.

- **Styl wersalikowy nie zmienia Unicode.** W dynamicznym TOEM małe ąęńśźż
  wyglądają jak duże. Poprawka samych ĄĘŃŚŹŻ nie naprawiła tekstu „są/przygodę”.
  Sprawdź faktyczne kody ze źródła oraz obie wielkości; hash fontu to nie dowód
  trafienia w używany glif. Krzywe oryginalnego Ó dały zgodne akuty bez skalowania.
- **Porównaj start bez moda przed przypisaniem awarii lokalizacji.** Native Deck
  miał DllNotFoundException FMOD także po odinstalowaniu; Proton przywrócił start,
  a Windows RC6 użytkownik potwierdził. Nie myl tego incydentu ze starszym
  wyzerowaniem obiektów ani nie deklaruj zgodności payloadu między platformami.
- **Backupy rozdzielaj również po platformie.** Steam może zostawić katalog stanu
  Linux po zmianie depotu na Windows; osobny slug Proton zapobiega przywróceniu
  niewłaściwego pierwszego backupu. RC6 sprawdza też hashe niezmienionych resS
  i globalgamemanagers.assets przed podmianą; powrót po aktualizacji Steam nie
  powinien być blokowany wyłącznie nieaktualnym hashem zależności.

Dowody i zakres: [cases/toem.md](cases/toem.md), Unity 2019.4.41f1 / IL2CPP /
natywny Linux x86_64, Steam AppID 1307580; UnityPy 1.25.4, fontTools 4.66.1.
Rendering PL w grze NIEPOTWIERDZONY (test na żywo u użytkownika).

- **UnityPy `env.file.save()` potrafi wyzerować niezmienione obiekty.** W tym
  buildzie pełny zapis resources.assets przez UnityPy 1.25.4 ustawił byte_size=0
  dla 237 z 239 obiektów (tekstury, materiały, shadery, sceny/prefaby UI); poprawne
  zostały tylko jawnie dotknięte (Font, I2 MonoBehaviour). Gra wystartowała w pustej
  białej scenie bez menu. Weryfikacja „ponownego odczytu" ograniczona do zmienianych
  obiektów TEGO NIE WYKRYJE — sprawdzaj WSZYSTKIE obiekty (get_raw_data()!=0 i, dla
  nietkniętych, bajtowa równość z oryginałem).
- **Chirurgiczna podmiana surowych bajtów jako pewny obejście.** Zamiast przepisywać
  cały plik: zparsuj tablicę ObjectInfo (v21: path_id i64 + byte_start u32 + byte_size
  u32, stride 20, byte_start względne do data_offset), podmień blob danego obiektu,
  zaktualizuj jego byte_size, przesuń byte_start wszystkich obiektów o start większym,
  popraw file_size (BE u32 @4). Reszta pliku pozostaje bajt w bajt. Działa dla wielu
  obiektów naraz (podmieniaj od największego byte_start). Zweryfikowane: 239/239
  obiektów czyta się, poza zmienianymi wszystko identyczne.
- **I2 Localization w IL2CPP: brak typetree, własny parser binarny.** Cały tekst w
  jednym MonoBehaviour `I2Languages` (resources.assets). read_typetree() zawodzi (brak
  zapisanego typetree w IL2CPP). TermData: Term + TermType(i32) + nLang(i32) + nLang×
  string + nTouch(i32) + nTouch×byte + align4 + extra(i32). Round-trip bajt w bajt
  możliwy czystym struct. Slot bez pl → nadpisanie nieużywanego języka (tu idx 11 tr)
  działa bez ruszania listy mLanguages; gracz wybiera ten język w menu.
- **IL2CPP TextAssety bywają danymi silnika, nie tekstem.** W TOEM 81/82 TextAssetów
  to ZIP-y z grafami A* Pathfinding (NavMesh), nazwane po scenach. Rozpoznaj nagłówek
  (PK) zanim uznasz TextAsset za tekst gracza.
- **fontTools: dodawaj glify przez glyf.glyphs[name] i hmtx.metrics[name].** Użycie
  `glyf[name]=g` nie synchronizuje glyphOrder i maxp.recalc rzuca AssertionError.
  Font dynamiczny: m_FontData TTF wewnątrz resources.assets (nie resS); wystarczy
  dopisać brakujące kontury, zachowując glyph order/cmap/metryki istniejących.
- **BepInEx 6 IL2CPP na natywnym Linuksie wymaga net6 CoreCLR + run_bepinex.sh +
  libdoorstop.so** — często niedostępne offline (dystrybucje bywają Windows-only lub
  BepInEx 5 Mono). Dla Linux natywnego preferuj chirurgiczny patch assetu; BepInEx
   działa dla Windows i dla Linux przez Proton.

## Bug Fables — legacy Font i ręczne podziały (2026-10-24)

Warunki: Unity 2018.4.12f1 / Mono / Windows x64 przez Proton, UnityPy 1.25.4.
Dowody: [cases/bug-fables.md](cases/bug-fables.md). RC3 zainstalowano i sprawdzono
hashami; rendering nowych fontów i layoutu w Unity **NIEPOTWIERDZONY**.

- **Cmap i puste cache nie rozstrzygają pokrycia.** Uzura miała 18 wpisów PL bez
  konturów; CharacterRects legacy dynamicznego Font były puste również przy innych
  źródłach. Sprawdź kontury TTF/CFF i prześledź rzeczywiste FontID konkretnej etykiety:
  Ranga drużyny używała D3Streetism, choć dialogi miały już poprawiony BubblegumSans.
- **Walidacja komend nie jest kontrolą pojemności.** Zachowanie wszystkich ręcznych
  line z EN powodowało kolizje z automatem zawijania dłuższego PL na screenach.
  Odróżnij prozę od list/szyldów/efektów na poziomie pola i strony; dopuszczaj jawne
  wyjątki line per klucz, chroniąc inne komendy i indeksy. unpauseline ma warunki
  runtime, nie jest zwykłym line. Estymacja hmtx nie gwarantuje CharacterInfo.advance.
- **Nazwy zasobów nie definiują schematu lokalizacji.** ResourceManager wskazywał
  rzeczywiste mapowania slotów, lecz EN/ES miały wyjątki liczby wierszy i minibubble.
  Zapis po ID z jawnymi wyjątkami i świeże porównanie wszystkich obiektów chroniły
  przed podmianą developerskiego TestRoom i utratą dodatkowych wpisów języka.

## Metal Slug Tactics — margines materiału TMP SDF (2026-10-24)

Warunki: Unity 2022.3.62f2 / Mono, Windows x64 Steam przez Proton, UnityPy 1.25.4.
Dowody: [cases/metal-slug-tactics.md](cases/metal-slug-tactics.md), aktualizacja 2026-10-24.

- **Poprawny glif może próbkować sąsiada.** W WYJŚCIE kreski obok Ś pochodziły z atlasu:
  odstęp około 5 px przy paddingu 9 i Big Outline. PPtr wskazał fallback ChakraPetch
  Regular. Obejrzenie cropu bez marginesu ukrywało przyczynę. Izolacja 24 px z zachowaniem
  danych/metryk zadziałała według użytkownika w grze; liczba dotyczy tego buildu/materiału.
- **Nie stempluj przyciętego pola SDF.** Łącz natywne pole bazy z pełnym gradientem dodatku,
  kontroluj padding i zachowanie wszystkich starych pikseli. Wagę ogonka mierz na trzonie,
  nie całym środkowym przekroju e/E/a. Zmiana bbox może wymagać bearingu, nie zmiany advance.
  Późniejsze wygładzenie w SS8 ma akceptację próbki i testy danych, **nie test Unity**.


## Emberville Demo — Unity 6, Unity Localization & Addressables, dynamiczny TMP (2026-10-26)

Szczegóły i dowody: [cases/emberville-demo.md](cases/emberville-demo.md). Unity 6000.1.17f1 / Mono / Windows x64, Unity Localization + Addressables 2.7.0; UnityPy 1.25.3.

- **Unity Localization z Addressables trzyma tabele w osobnym bundle string-tables.** 1799 wpisów w 41 tabelach MonoBehaviour `StringTable` z kluczami w osobnym `SharedTableData`. UnityPy deserializuje `m_TableData` bez uszkodzeń nagłówków i metadanych.
- **Tagi akcji Unity Input System to pojedyncze symbole wejścia.** Ciągi `<Move>`, `<PrimaryAttack>`, `<Interaction>`, `<ToggleInventory>`, `<Submit>` itp. to nie niesparowane tagi HTML, lecz symbole akcji. Wymagają dodania do `VOID_TAGS` w adapterze walidatora.
- **Akcent ostry z 1 modułu wygląda jak kropka.** W modularnym foncie pikselowym FontStruct pojedynczy kwadracik nad literą (`acute_lower`) optycznie przypomina kropkę w `ż`. Zamiana na 2-blokowy schodek ukośny przywraca czytelny akcent ostry w `ć, ń, ó, ś, ź`.
- **Ścieżki w archiwach ZIP na Windows:** `build.py` copy-installera wymaga `as_posix()` przy weryfikacji wpisów przez `z.read()`, aby uniknąć błędów `KeyError` wynikających z separatorów `\`.


## Roots of Pacha — Unity 2021.3.26f1, Addressables JSON, SmartFormat, BepInEx + podmiana bundla (2026-10-26)

Szczegóły i dowody: [cases/roots-of-pacha.md](cases/roots-of-pacha.md). Unity 2021.3.26f1 / Mono / Windows x64 i Linux natywny; Addressables 1.19.19; UnityPy 1.25.4.

- **Addressables ze StreamingAssets bez weryfikacji CRC:** silnik nie sprawdza sum kontrolnych lokalnych bundli. Bezpośrednia podmiana TextAssetu w `pt_locales.json_<HASH>.bundle` działa stabilnie bez błędów CRC czy integrity checków Addressables.
- **Tekst bazowy EN w MonoBehaviour, pozostałe języki w bundlach:** Angielski nie ma pliku locale w Addressables – jest osadzony w obiektach `LocalString.content`. Wersje językowe to TextAsset JSON `{"UUID": "tekst"}`.
- **SmartFormat wspiera 3-częściową polską liczbę mnogą:** Silnik gry obsługuje pełną składnię `{n:p(pl):forma1|forma2|forma3}` bez konieczności modyfikowania biblioteki.
- **Nakładka BepInEx z zabezpieczeniem source-check:** Hook `LocalString.Translation` oraz `LocalString.Content` z weryfikacją `entry.Source == local.GetRawContent()` zapewnia odporność na aktualizacje gry (przy zmianie dialogu gra bezpiecznie cofa się do angielskiego oryginału).
- **PixelOperator z brakującymi glifami PL:** oryginalny font pixel-art ma tylko `ó/Ó` (2/18). Wersję 18/18 uzyskano przez proceduralne dorysowanie 16 glifów w TTF zachowując siatkę pikseli.


### Roots of Pacha — kolejność dynamicznych fallbacków (2026-10-27)

Windows/Unity 2021.3.26f1: własny FontsFallbackChains.Load dopisuje fonty
w kolejności ukończenia równoległych ładowań. Po zmianie fontu należy sprawdzić
faktyczne źródła glifów i kolejność fallbacków; samo czyszczenie cache TMP
nie naprawia Noto poprzedzającego PixelOperator. Potwierdzony test trzech rund
Pixel→Noto→Pixel i osobny bundle czterech źródeł PL opisano w
[cases/roots-of-pacha.md](cases/roots-of-pacha.md). Nie uogólniać tej kolejności
na natywne TMP ani inne gry bez sprawdzenia ich loadera.

## Enigma of Fear — Unity 6 IL2CPP, I2 Localization, TMP SDF + DXT1/5 w .resS (2026-11-15)

Szczegóły i dowody: [cases/enigma-of-fear.md](cases/enigma-of-fear.md). Unity 6000.3.21f1 (Unity 6) / IL2CPP x64 / Windows / Proton; I2 Localization 18 854 termy; 250+ tekstur dowodów i rekwizytów 3D.

- **Unity 6 IL2CPP i I2 Localization bez typetree:** Obiekt `I2Languages` (PathID 101412, 14,8 MB) w `resources.assets`. Zapis przez `UnityPy.save()` powoduje korupcję tabeli lub błąd `ValueError: Expected to read 0 bytes, but only read N bytes`. Rozwiązanie: autorski kodek binarny (`tools/i2_tool.py`), 100% bajtowy round-trip (14 803 916 B). Podmiana Slotu 1 (`en-US`) z etykietą wyświetlaną „Polski” zapewnia automatyczny start gry po polsku na Steam.
- **Odseparowanie stałych assetów i Kickstartera:** Z 18 854 wpisów wyizolowano 12 160 nagrobków wspierających z Kickstartera (`Tumbas/`) oraz 58 ścieżek `Fontes/`, chroniąc strukturę przed uszkodzeniem.
- **Dwujęzyczne źródło przekładu:** Tłumaczenie na bazie angielskiego (struktura, tagi TMP `<line-indent>`, `<size>`) z weryfikacją w oryginalnym brazylijskim portugalskim (kanon uniwersum *Ordem Paranormal* i intencje autorów).
- **TMP SDF strumieniowane z .resS:** Atlasy TextMeshPro nie leżą w `.assets`, lecz ich piksele mipv leżą w 9,1 GB pliku `resources.assets.resS`. Wstrzyknięcie 18/18 polskich znaków do `Exo2-Bold SDF` i `merriweather.light SDF` wykonano na znanych offsetach bez przebudowy całego kontenera.
- **Wsadowa lokalizacja tekstur DXT1/DXT5 w pamięci RAM:** Zamiast operacji przez UnityPy na wielogigabajtowym `resS`, użyto bezpośredniego strumieniowego I/O (`seek`/`write`) w połączeniu z `etcpak` do kompresji w locie (~0,15 s na teksturę 2048×2048). Wygenerowano i wstrzyknięto 11 rekwizytów fizycznych (koperty, tablice, graffiti, UV) oraz wsadowo 239 stron dokumentów akt śledczych (w 35 s). Rozmiar pliku `resS` pozostał dokładnie identyczny z oryginałem (9 136 993 920 B).

## Przypadki (indeks: `cases/INDEX.md`)
- `cases/ale-abbey.md` — IL2CPP + BepInEx 6; TSV z mieszanymi końcami linii; cykl inicjalizacji TMP w pluginie.
- `cases/blue-prince.md` — IL2CPP + XUnity.AutoTranslator; statyczne TMP SDF przebudowane z natywnego TTF.
- `cases/emberville-demo.md` — Unity 6, Unity Localization & Addressables, dynamiczny TMP.
- `cases/enigma-of-fear.md` — Unity 6 IL2CPP, I2 Localization, TMP SDF + wsadowe tekstury DXT1/5 w .resS.
- `cases/fallen-aces.md` — Unity 6000.3 Mono, zewnętrzne TXT i szablony TMP, 4 atlasy łatane w runtime przez BepInEx. Wniosek dla hooków Harmony: ustal klasę deklarującą odziedziczoną metodę i dopasuj do niej typ `__instance`. Operacje na typie pochodnym poprzedź sprawdzeniem typu.
- `cases/fran-bow.md` — Mono + Harmony na `TMP_Text`; fallback TMP z dynamicznego `Font` + podzbiór TTF; tekstury `SpriteRenderer`/`Image` z `textures.bin`.
- `cases/monster-sanctuary.md` — Mono; własna baza LocaData w MonoBehaviour; fonty 2D Toolkit.
- `cases/monster-train.md` — I2 Localization + Ink (cz. 1 serii); TMP statyczne.
- `cases/monster-train-2.md` — I2 Localization + Ink (cz. 2); crash FontEngine przy strumieniowanych atlasach.
- `cases/pokemon-bd-udpre.md` — IL2CPP z narzędziami projektu (CLI eksport/import MSBT); fallback TMP z OTF.
- `cases/the-seance-of-blake-manor.md` — Mono + BepInEx 5; Dialogue System; pułapki XUnity.
- `cases/the-last-gas-station.md` — Unity 6 IL2CPP, I2 Localization (`data.unity3d`), `Ermilov-bold` z `FontPL v2` + `PixeloidMono` w trybie Dynamic + bundle Addressables.
- `cases/windblown.md` — Unity 6 IL2CPP, Unity Localization (`19` tabel `StringTable` z `TypeTree` w bundlach Addressables 2.9.1), `LTMuseum-*` `FontPL v2` Hybrid SDF; pułapka dynamicznych TMP z `m_IsReadable=False` i `.resS` oraz krzyżowych `_MainTex` w materiałach.
- `cases/gra-unity-webgl-1.md` — WebGL / UnityWebData1.0; MonoBehaviour bez typetree; TMP + fonty legacy.
- `cases/milki-delivery.md` — Unity 6 Mono (Linux) + BepInEx 5; statyczny parser CLI metadanych DLL przy braku typetree; dynamiczne `TMP_FontAsset.CreateFontAsset` z własnych TTF/OTF.
- `cases/the-pale-beyond.md` — Unity 2021.3.45f2 Mono + BepInEx 5; Ink JSON (`ThePaleBeyondAlphaScript`, 38 263) przez Harmony Prefix na `Ink.Runtime.Story(string)` + `DOMINICA-PL` (FontPL v2) i dynamiczne fallbacki TMP.
- `cases/murders-on-the-yangtze-river.md` — Unity 2019.4 IL2CPP + HybridCLR + YooAsset 2.0.0 (little-endian `FileCRC` w manifeście), JSON w `ConfigData/*_en_*.bundle`, 8 bundli TMP SDF (`font-deprecated`).
- `cases/chained-echoes.md` — Unity 2020.3.36f1 IL2CPP (Linux natywny), BGDatabase v7 + Pixel Crushers Dialogue System w Addressables, `FontPL v2` + legacy bitmapowe `UnityEngine.Font` (`uv.height < 0`).

## The Colonists — Unity 2021.3.45f2 Mono, I2

[Przypadek](cases/the-colonists.md). Po Replace odtwarzać dodatkowy język przed filtrem kodów. W tym buildzie I2 wymagało LF po cytowanym ostatnim polu. Sprawdzić wynik GetTranslation i restart.
