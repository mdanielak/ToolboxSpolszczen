# Beacon Pines — Unity 2021.3.45f2 / Mono, Windows x64 (Steam)

Pierwotny stan wiedzy: 2026-10-12 (RC9); aktualizacja v0.9.1/BepInEx z 2026-10-14 poniżej. Projekt `Beacon Pines_PolishTranslation`, RC9. Źródła: `ANALIZA.md`, `docs/{ENGINE-CASE,FONT,EKSTRAKCJA,PAKOWANIE,POSTEP}.md`, kod `tools/`, `package/build.py`, `package/check_release.py`, instalator RC9 i podgląd Neuchy. Przejrzano źródła, nie uruchamiano teraz skryptów ani gry; historyczne wyniki testów pochodzą z dokumentacji projektu i kodu kontroli.

## Tekst i round-trip

- Build: `Beacon Pines_Data/Managed/Assembly-CSharp.dll`, jeden UnityFS Addressables w `StreamingAssets/aa/StandaloneWindows64/` i `catalog.json`. UnityPy 1.25.4; Python 3.12.3.
- W bundlu 481 TextAsset; eksport Lukascript początkowo 7548 pól, w RC9 7631 (w tym później odnalezione zadania `addToDo`, dymki `bubbleText` i 33 `choiceNameAlt`). UI, opisy Kroniki, napisy na teksturach i literały DLL są osobnymi warstwami. Liczba rekordów CSV nie dowodzi pełnej lokalizacji.
- Z katalogu projektu: `.venv/bin/python tools/lukascript.py export` → edycja UTF-8 `translation/lukascript_pl.csv` → `.venv/bin/python tools/lukascript.py import`. ID to pathID:index:pole; eksporter odmawia nadpisania CSV, importer pinuje SHA oryginalnego bundle, sprawdza EN i tagi/placeholdery, zapisuje `work/integrated/`, otwiera wynik ponownie. Import sam nie poprawia katalogu.
- Pierwszy audyt pominął 33 `addToDo`, bo opis jest w argumencie 1, oraz krótkie `bubbleText`, bo filtr wymagał spacji. Naprawa eksportera opiera się na roli argumentu; kontrola wydania niezależnie liczy zadania i dymki ze źródła.
- Po zmianie bundle: `.venv/bin/python tools/catalog_sample.py` sprawdza oryginalne CRC/rozmiar, liczy CRC nieskompresowanych bloków UnityFS i aktualizuje `catalog.json` na kopii. Schemat opcji katalogu jest warunkowy dla tego buildu, nie uniwersalny.
- Typetree wielu MonoBehaviour nie dawało pełnego round-tripu TMP; `tools/menu_sample.py` używa kontrolowanych bajtowych pól na kopiach scen/resources i porównuje pozostałe obiekty po zapisie.
- Od RC8 warianty `choiceNameAlt` oddzielają odmienione słowo w zdaniu od klucza Talizmanu; 17 dynamicznych wartości mapowanych jest tylko przy konkretnych polskich szablonach w DLL. Warunki, klucze i dane zapisów pozostają EN. Patcher DLL ma przypięty SHA; zmiany CIL sprawdzono statycznie, wykonania w CLR/Unity nie potwierdzono.

## Fonty — błąd, obejścia i zakres potwierdzenia

- Zrzuty **użytkownika** z wcześniejszej próbki pokazały polski tekst, ale kwadraty zamiast części liter. To nie był błąd kodowania CSV: źródłowe TTF zawierały PL, aktywne tablice TMP/atlasy nie. Nazwy fontów ani `m_SourceFontFile` innych komponentów nie wskazują fontu danego ekranu.
- RC1–RC8: `tools/font_sample.py` na kopii `resources.assets` podpina źródłowy Merriweather do dwóch dynamicznych TMP z NULL i włącza MultiAtlas w ośmiu konkretnych fontach. Sprawdza offsety, źródła, atlasy i brak zmian innych obiektów po ponownym odczycie. Użytkownik potwierdził „Działa!” dla zainstalowanej **częściowej próbki**; nie potwierdził wszystkich 18 znaków/ekranów.
- Późniejszy screen użytkownika: przycisk „wróć” w Kronice nadal pokazywał kwadrat. PPtr wskazał `resources.assets:28550` → **Neucha SDF 24698**, materiał 72, a nie font książki. Historyczne RC7 podmieniło tylko ten przycisk na Merriweather; to nie naprawiło dymków używających Neuchy.
- RC9: TextBubble → TextAnimatorSimple → TMP, 291 odnalezionych odwołań do wspólnego Neucha 24698 w sprawdzonych scenach/resources/sharedassets. Stary statyczny atlas: 97 znaków, 0/18 PL, NULL źródła. Oficjalny Neucha TTF ma tylko ó/Ó; sprawdzono zgodność 97 indeksów glyph oryginalnego atlasu z tym TTF.
- Za odrębną zgodą fontTools 4.66.1 w projektowym `.venv`; `.venv/bin/python tools/neucha_pl.py` tworzy Neucha PL (16 nowych liter). Zachowuje 286 starych konturów, indeksów i metryk, dodaje akcenty z Neuchy oraz nowe ogonki/ukośne kreski. Błędny kierunek konturu ł/Ł dał jasne wycięcia: odwrócono kierunek i ustawiono flagi overlap. Przy `glyf[name] = glyph` pobierać bieżący glyphOrder **przed** dopisaniem, inaczej zdubluje się nazwa.
- Import RC9: nowy Unity Font pathID 31844, Neucha TMP 24698 → źródło 31844 + Dynamic/MultiAtlas; atlas 309, materiał 72 i dawne tabele bez zmian. „wróć” 28550 przywrócono do Neuchy. Nie nadpisano Merriweather ani 291 osobnych komponentów. UnityPy 1.25.4 potrafi zwrócić stare `get_raw_data()` z readera po zapisie; porównywać `.data` i **ponownie otwarty plik**. Skrypt sprawdza komplet obiektów po zapisie.
- Wcześniejsze kropki nachodzące na „WCZYTYWANIE” były osobnym animowanym obiektem, nie wadą fontu; RC7 wyłączył GameObject. Przed regenerowaniem glifów rozdziel błąd atlasu od układu/animacji.
- Podgląd `work/new-fixes/RC9/neucha-polskie-znaki.png` obejrzany; Pillow czyta osadzony TTF z kopii zasobu. Użytkownik zaakceptował tę **próbkę** („Bardzo dobrze to wygląda, akceptuję”), nie rendering TMP. W ZIP źródło 18/18 PL i zgodność z zaakceptowanym TTF raportuje `package/check_release.py`; OFL 1.1 i NOTICE dołączono. Generowanie atlasu oraz wygląd Rollo/Jetsona/„wróć” w Unity **NIEPOTWIERDZONE**.

## Paczka i granice testów

- Budowa `.venv/bin/python package/build.py` (odmawia nadpisania RC9); kontrola `.venv/bin/python package/check_release.py`. RC9 ZIP: `package/dist/BeaconPines_PL_RC9.zip`, SHA256 `af744d87944b0fe8581cf1548d50c89ca05024b17cdf9af5641602a2023ac66e`, 11 plików payloadu. Względem RC8 tylko `resources.assets` zmienił dwa obiekty i dodał Font; pozostałe 10 plików bez zmian. Raportowana kontrola: ZIP CRC/SHA, tekst i placeholdery, katalog, TMP/font, BC7; makieta Linux instalacja/ponowienie/cofnięcie 11/11.
- Instalator RC9 SH/PS1 kopiuje pełne pliki **bez sprawdzania SHA źródła/payloadu przy instalacji**, zachowuje pierwsze backupy i zapisuje log. Makieta Linux nie potwierdza Windows/pwsh, fizycznego Steam Decka ani bezpieczeństwa na dowolnym buildzie; brak transakcji całej paczki. RC9 nie zainstalowano w prawdziwej grze; według ostatniego odczytu projektowego gra miała RC5 i oryginalny DLL. Runtime RC9/nowego DLL **NIEPOTWIERDZONE**.
- Stan historyczny RC1/RC5 i akceptacja poprzednich ekranów nie stanowią testu RC9. W szczególności samo 18/18 w TTF oraz akceptacja obrazu Pillow nie dowodzą, że dynamiczny TMP wygeneruje wszystkie glify; konieczny test w Unity na dymkach Rollo/Jetsona, Kronice i wcześniej zapisanych stronach.
- Retusz 31 napisów na ośmiu Texture2D BC7 jest odrębny od fontów TMP; `tools/graphics.py` ogranicza podmianę do bloków 4×4, osobno dla wariantów dziennych/nocnych. Nie wszystkie grafiki są po polsku; akceptacja podglądu szyldu nie jest testem w grze.

## Aktualizacja 2026-10-14 — v0.9.1 i BepInEx PROTOTYP2

Zakres dowodów: ten sam znany Steam/Unity/Mono, nie potwierdzenie Epic/GOG. Przeczytano dokumentację `docs/{BEPINEX,FONT,PAKOWANIE,POSTEP}.md`, narzędzia fontów/importu/pluginu/instalatora oraz końcowe logi `package/dist/BeaconPines_PL_v0.9.1-check-2.log` i `BeaconPines_PL_BepInEx_Windows_PROTOTYP2-check.log`. Przy zapisie tej lekcji nie uruchamiano ponownie testów ani instalatorów.

### Fonty — sprawdzone dane, nie obietnica runtime

- Kontrola końcowego ZIP v0.9.1 ponownie potwierdziła źródło Neucha **18/18 PL**, zgodność z zaakceptowanym TTF i zachowanie 286 dawnych glifów. Akceptacja użytkownika nadal dotyczy obrazu Pillow; nie pojawił się dowód renderowania nowej Neuchy w Unity.
- Oddzielny plugin przenosi ten sam `Neucha-PL.ttf`, z OFL/NOTICE, zamiast ponownie rysować lub wybierać inny krój. Generator porównuje bajty TTF z Font 31844 pinowanego wydania i plikiem autora; kontrola cmap obejmuje także „”’–—…. To sprawdzony sposób uniknięcia rozjazdu źródeł między dystrybucjami, nie test atlasu.
- Kompilacja ujawniła ograniczenia **rzeczywistych DLL tego buildu**: brak m.in. GUI.Button i settera Canvas.renderMode, niedostępny publicznie setter sourceFontFile oraz internal FontEngine.GetGlyphIndex/TryAddGlyphsToTexture. Sama dokumentacja pełnego Unity API nie wystarcza do budowy pluginu.
- Rozwiązanie problemu kompilacji: panel F8 na istniejącym canvasie, rozpoznane pole m_SourceFontFile i refleksja do statycznie potwierdzonych sygnatur FontEngine. Finalny plugin kompiluje się przeciw bibliotekom Mono gry; nie jest to dowód poprawności natywnych wywołań.
- **Eksperyment, NIE sprawdzona naprawa runtime:** dla ośmiu TMP plugin ustawia źródło/Dynamic/MultiAtlas i TryAddCharacters; dla Neuchy próbuje wczytać TTF przez LoadFontFace oraz dopisać brakujące PL/interpunkcję do dodatkowego statycznego atlasu, bez kasowania starego atlasu/glifów/materiału. Działanie FontEngine, materiałów dodatkowego atlasu i renderowania pozostaje **NIEPOTWIERDZONE**.
- W statycznej inspekcji TryAddCharacters badanego TMP po TryAddGlyphsToTexture nie było Apply. Prototyp nie nadpisuje wyniku FontEngine ponownym Apply; **nie traktować tego jako uniwersalnej recepty dla innych TMP ani potwierdzonej diagnozy błędu GPU**.
- Panel F8 obejmuje menus, ink_font, PlayfairDisplayBlack i Neucha SDF, ale nie był oglądany w grze. Do rozstrzygnięcia wymagane screeny książki/menu/„wróć”/dymków i log loadera; cmap 18/18, udana kompilacja ani brak wyjątku nie zastępują tego testu.

### Port danych i pułapki generatora

- Dane pobrano z pinowanego ZIP v0.9.1, zweryfikowano rozpakowany payload; nie importowano ponownie na już zmodyfikowane assety. Pełny zakres obejmuje 481 TextAsset i 7631 pól (7586 niepustych PL), nie tylko próbkę dwóch skryptów.
- 481 zasobów daje **476 unikatowych treści**, bo część skryptów jest identyczna; generator początkowo błędnie wymagał unikatowego SHA każdego obiektu. Dedup dopuszczono dopiero po sprawdzeniu identyczności wynikowego PL. Liczba obiektów, treści i przetłumaczonych pól to różne wielkości.
- `choiceNameAlt` może być pusty: walidacja musi odtworzyć fallback eksportera do choiceName. Protobuf pomija puste `lines`; test zakładający zawsze obecne pole zgłaszał fałszywy błąd. Klucze Talizmanów są małymi literami (`shit`, nie etykieta `Shit`). Poprawiono testy/generator, nie dane fabuły.
- `Path.with_suffix('.zip')` dla nazwy `...v0.9.1` obcina `.1`; źródłowy ZIP trzeba wyznaczyć przez dopisanie `.zip` do pełnej nazwy. Pierwszą próbę zatrzymał brak błędnie wyznaczonego pliku.
- Dopasowanie pluginu po SHA treści JSON usuwa tylko whitespace **poza stringami**. Testy Python↔C# sprawdzają zachowanie spacji/escapowania. Inny porządek pól lub zapis escape może nadal nie pasować — to nie pełna normalizacja semantyczna JSON.
- Rozdzielenie prezentacji od logiki potwierdza statyczny IL: Card.Initialize bierze nazwę CardInfo, a TextEvaluator.FillVariables obsługuje również warunki. Dlatego 32 nazwy mapowane są tylko na etykietach kart, 17 wartości tylko w 39 pełnych kontekstach PL; nie globalnie w save/warunkach.
- `tools/bepinex/build_full.py` i `check_full.py` przeszły kompilację oraz **3386 asercji syntetycznych** na danych, bez uruchamiania DLL gry/Unity/Harmony. Osiem rekonstrukcji tekstur z 92 kafelków BC7 dało dokładne bajty v0.9.1; kopiowanie tych kafelków na GPU nadal **NIEPOTWIERDZONE**.

### Dystrybucja i granice zgodności

- Wersje Steam v0.9.1, Epic DRAFT1 i BepInEx PROTOTYP1/2 są oddzielne. W PROTOTYP2 usunięto globalną blokadę 14 SHA gry; pozostają Windows x64 Mono, zgodność API i kontrola treści pojedynczego skryptu. Niezgodny skrypt ma zostać pominięty z logiem, nie częściowo zmieniać logikę. **Brak blokady buildu nie dowodzi zgodności Steam/Epic/GOG.**
- Nazwa bundla Epic ani podobieństwo katalogów nie potwierdzają zgodności DLL/zasobów. DRAFT1 podmienia parę katalog/bundle Steam, nie settings.json; nie uzyskano testu runtime ani pełnych oryginałów Epic/GOG. BepInEx nie podmienia katalogu/bundli, ale też nie został uruchomiony w grze.
- PROTOTYP2: 60 plików ZIP, 32 pliki payloadu, 22 niezmienione pliki loadera BepInEx 5.4.23.5; sprawdzone CRC/SHA, zgodność folderu, źródła/licencje, BAT CRLF i PS1 BOM. W przeciwieństwie do starej paczki assetowej instalator BepInEx zawiera kontrolę hashy payloadu — nie hashy buildu gry.
- `package/build_bepinex_full.py` używa osobnego szablonu: jawne -GamePath ma pierwszeństwo, potem wykrywanie; zero/wiele instalacji Steam pyta Read-Host o ścieżkę i Enter, pusty Enter anuluje. Kontrole PS1 były **tylko statyczne**, nie ma pwsh; nie deklarować przetestowanej instalacji/cofania Windows. Wcześniejsze makiety Linux dotyczyły innych instalatorów.
- Środowisko autora: projektowy `.venv/bin/python` 3.12.3, UnityPy 1.25.4, dnfile 0.18.0, dncil 1.0.2, fontTools 4.66.1; SDK 8.0.426 lokalnie w work. Roslyn z referencjami Mono, bez NuGet; SDK/.NET 8 nie jest zależnością pluginu u gracza. Komendy z repo: `.venv/bin/python -B tools/bepinex/build_full.py`, następnie `package/build_bepinex_full.py` tym interpreterem; kontrola `tools/bepinex/check_full.py --package`.
- Korekta historycznego stanu instalacji: późniejszy zapis projektu wskazuje zgodność plików gry z RC9/v0.9.0, nie RC5. Nie ustalono czasu/wykonawcy tej instalacji i nie uzyskano z niej testu fontów. Port BepInEx nie zmieniał gry/zapisów. Normalne uruchomienie gry może utrwalać polskie opisy w save, choć plugin sam nie zapisuje plików save.

## Aktualizacja 2026-11-02 — v1.0.0-agnostic (porzucenie BepInEx, model direct-copy wzorem hiszpańskiego tłumaczenia)

- **Przyczyna odrzucenia BepInEx:** BepInEx 5.4.23.5 w runtime ulegał natychmiastowym awariom (`MissingMethodException`, `TypeLoadException`) z powodu agresywnego strippingu Unity Mono w tym buildzie gry (brak `Module.GetPEKind`, `IGrouping`2`, `File.ReadAllLines` itp.). Port modowy okazał się niepraktyczny. Decyzją projektu BepInEx został całkowicie zarzucony.
- **Model direct-copy wzorem hiszpańskim:** Przyjęto sprawdzoną architekturę bezpośredniej podmiany plików gry (wzorowaną na działającym wydaniu `Beacon_Pines_Traduccion_esES_v2.2`).
- **Instalator multiplatformowy (Windows + Linux/Steam Deck):**
  - Automatyczne wykrywanie katalogu instalacji Steam (skanowanie bibliotek `libraryfolders.vdf`, rejestru Windows `HKCU`/`HKLM` oraz standardowych ścieżek `/home/deck/...`).
  - Interaktywny fallback: gdy gra nie zostanie znaleziona automatycznie, instalator pyta użytkownika o podanie ścieżki (brak nagłego błędu).
  - Całkowity brak blokowania sumami SHA (instalator „agnostic” wobec stanu wyjściowego gry).
  - Bezpieczny backup: tworzenie katalogu `Beacon Pines_Data/KopiaZapasowa_Oryginal` przed pierwszą podmianą plików.
  - Odinstalator `odinstaluj.bat` / `odinstaluj.sh` przywracający 1:1 oryginalne pliki z backupu.
  - Logowanie do pliku i kolorowe podsumowania w konsoli (zielony sukces `[OK]`, czerwone błędy `[BŁĄD]`).
- **Zweryfikowane poprawki runtime v1.0.0 w grze:**
  1. Fonty (18/18 PL): Połączenie `ink_font` (Path ID 24642) z `Merriweather-Regular` (Dynamic/MultiAtlas) oraz dedykowany krój Neucha PL (Path ID 31844) dla dymków postaci Rollo/Jetsona i UI.
  2. Ekran wczytywania (`level0`): Wyłączenie obiektu `ellipses` (Path ID 47, `m_IsActive = False`) i wyśrodkowanie tekstu „Wczytywanie” — usunięto problem nakładających się kropek.
  3. Dubbing narratorki (1473 kwestie): Wstrzyknięte znaczniki `vo_override: <EN_key>` do Addressables oraz dynamiczny resolver `BookVoice.Resolve` w `Assembly-CSharp.dll`, dzięki czemu angielski dubbing narratorki odtwarza się poprawnie przy polskim tekście.
  4. Wybór słów w Księdze: Wstrzyknięty `ChoiceMeshFix` w `Assembly-CSharp.dll` eliminujący wyjątki siatek wielomateriałowych TMP.
- **Dystrybucja:** Paczka `BeaconPines_Spolszczenie_v1.0.0-agnostic.zip` (118.04 MB) zawiera komplet 11 podmienianych plików, skrypty instalatora/odinstalatora, licencje OFL dla Neuchy oraz dokumentację `CZYTAJ_MNIE.txt`.


