# Party Hard — Unity 5.4.1f1 / Mono (Linux Steam)

Stan wiedzy: 2026-10-12; źródło: projekt `PartyHard_PolishTranslation`, `docs/EKSTRAKCJA.md`, `docs/FONT.md`, `docs/PAKOWANIE.md`, `docs/POSTEP.md`, narzędzia i screen użytkownika. AppID 356570; numer buildu Steam nieustalony. Wyniki z Linuksa nie dowodzą zgodności plików Windows/GOG.

## Tekst i import — potwierdzenie offline

- `PartyHardGame_Data/resources.assets` zawiera `lang_eng` (TextAsset pathID 1077) i `lang_eng_censored` (1055). `En.xml` z tekstem o Transformerach oraz `Localization` NGUI nie mają potwierdzonej przynależności do gry; nie integrowano ich.
- W obu `lang_eng*.xml` atrybuty `value` są kluczami; pozostawiono je po angielsku, tłumaczono treść węzłów. `tools/localization.py verify` porównuje eksport EN z oryginałem, strukturę XML, atrybuty i placeholdery.
- Z katalogu projektu: `python3 tools/localization.py extract`; `python3 tools/localization.py verify`; `.venv/bin/python tools/localization.py sample` i `build` (UnityPy 1.25.4). Próbka i integracja zapisują **kopie** do `work/sample/` i `work/integrated/`, po zapisie otwierają asset na nowo i porównują tekst. Nie wklejać dłuższego XML bajtowo w oryginalny asset — zmienia offsety obiektów.
- `tools/hardcoded_text.py` podmienia na kopii DLL 74 wybrane, unikatowe literały UTF-16LE w `Assembly-CSharp.dll`, dopełniając do długości #US; kontroluje resztę bajtów. Pomija ciągi będące kluczami XML. Nie jest to spis całego tekstu gry.
- Screen RC3 od użytkownika pokazał angielski cel mimo przetłumaczonego XML `<Objective>`; odrębny literał DLL `Objective: kill them all!` dodano od RC4, kolejne warianty celu od RC6. Ich wyświetlania po tej zmianie nie sprawdzono w grze.

## Fonty — problem, sprawdzony zakres, brak potwierdzonej naprawy

- UnityPy odczytuje dziewięć osadzonych fontów z danymi TrueType (`calibri*`, `eurof35`, `PickupFont-eurof35`, `Jura-Medium`); `m_CharacterRects` są puste. `fc-query` potwierdził komplet 18 PL liter dla Calibri, eurof35 i Jura. `tools/font_sample.py`/Pillow renderuje `docs/font-probka.png` z danych osadzonych fontów: jest to wyłącznie próbka **offline**, zaakceptowana przez użytkownika.
- W tym samym `resources.assets` znaleziono siedem deskryptorów BMFont z atlasami Texture2D: `k8x12_12px`, `zpix_12px`, `fzxs16_16px`, `calibri_16px`, `simsun_12px`, `simsun_jp_12px`, `Impact`. Tylko `calibri_16px` ma komplet 18 znaków PL; sześć pozostałych ma braki (Impact: ASCII). Dodatkowy `Roboto-Regular` TrueType występuje w sharedassets0.
- Nie zmapowano PPtr fontów do rzeczywistych etykiet: UnityPy 1.25.4 nie odczytał typetree dziesiątków tysięcy MonoBehaviour bez właściwych schematów (`Expected to read ... bytes`). Nie da się wywnioskować użycia kroju z samej obecności deskryptora/TTF lub wyszukiwania jawnych nazw.
- Screen **RC3 dostarczony przez użytkownika**, `work/20261011221703_1.jpg`, pokazuje m.in. „WZNÓW”, „UŻYJ”, „SŁUCHAJ”, „ZABÓJSTWA”: na tym ekranie część znaków PL działa w runtime. Nie rozstrzyga, który font je narysował, czy pozostałe znaki/ekrany działają ani czy inne wydanie Windows ma te same zasoby. Na screenie widać też za długie „ZACZNIJ OD NOWA”; później skrócono XML do „Od nowa”, ale wygląd po zmianie NIEPOTWIERDZONY.
- **Nie wykonano poprawki atlasów.** Zalecany następny krok, nie sprawdzony wynik: wyznaczyć PPtr etykiety → deskryptor i atlas, sprawdzić faktyczne 18 glifów oraz czytelność, a dopiero przy brakach przygotować poprawkę konkretnej kopii fontu i porównać wszystkie stare glify po zapisie. Nie przenosić metody atlasów TMP z Bloomtown wprost na BMFont Unity 5.4.

## Paczka, niezgodny build i granice testu

- `package/build_native.py` (Python 3.12 u autora) buduje delty COPY/ADD dla `resources.assets` i DLL; odtwarza je z oryginałów i porównuje SHA256 z kopią integracyjną. ZIP nie zawiera pełnych assetów/EXE ani wymogu Pythona dla odbiorcy. Linux: sh i narzędzia GNU; Windows: BAT + PowerShell 5.1, **nieuruchomione tutaj**.
- `0.2.0-rc1`: porzucono sztywny SHA źródła, zachowano weryfikację odtworzonego wyniku przed podmianą. Screen błędu od użytkownika z Windows GOG: źródła rozpoznano, ale `resources.assets` dał inny wynik i instalator odmówił przed zapisem. Zgodność gry GOG NIEPOTWIERDZONA.
- `0.2.0-rc3`: osobny `instaluj-force.bat` przekazuje `-Force` bez drugiego pytania; może zapisać inny wynik COPY/ADD z backupem i znacznikiem do cofnięcia. To **eksperyment**, nie naprawa różnic buildu ani gwarancja uruchomienia; test FORCE, odinstalowania FORCE, Windows i gry: NIE WYKONANO.
- ZIP RC3 (SHA256 `0cc3282029c700af194d08c7ac798cdae57653be2be8ee24be64847312924981`) sprawdzono odczytem/CRC i porównaniem payloadu z RC2; normalny cykl install → repeat → uninstall na kopii Linux wykonano dla RC2 o identycznych skryptach Linux poza wersją. Oryginałów gry nie nadpisywano. Nie deklarować pełnego spolszczenia ani odporności na przerwanie zasilania; potrzebny test na oddzielnej kopii GOG i w grze.

### Otrzymany wariant GOG — 0.2.1-gog-rc1 (2026-10-12)

- Dwa udostępnione pliki GOG różnią się od Linux Steam rozmiarem i SHA; XML `lang_eng*.xml` pozostały bajtowo takie same, ale pathID GOG to 1086/1063 zamiast 1077/1055. Wszystkie 74 literały DLL występowały raz. Screen błędu RC3 od użytkownika potwierdził, że FORCE pomija tylko SHA wyniku: COPY poza końcem krótszej DLL kończy się `Niepoprawny zakres patcha` bez podmiany.
- `tools/build_variant.py` integruje na kopiach tych dwóch źródeł; UnityPy po zapisie odczytał ponownie oba XML, a porównanie 167 228 obiektów wykazało zmiany tylko tych dwóch TextAsset. DLL zachowała długość i pozostałe bajty. `package/build_native.py --variant gog` tworzy osobną małą deltę COPY/ADD powiązaną z SHA obu wejść, nie pełny zestaw plików gry; nie wybiera automatycznie Steam i nie dołącza FORCE.
- Końcowy ZIP `PartyHard_PL_0.2.1-gog-rc1.zip` przeszedł CRC/odtworzenie SHA; na kopii GOG/Linux z rozpakowanej paczki instalacja→ponowienie→cofnięcie zachowały i przywróciły backupy. Zmieniona DLL odmówiona przed zapisem. Windows/PowerShell, działanie gry, ewentualne DLC i fonty tej wersji: **NIEPOTWIERDZONE**. To wariant dla badanego hasha, nie uniwersalny instalator; dystrybucja pełnych zasobów Steam nie rozwiązuje różnic buildu.
