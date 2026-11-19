# TROUBLESHOOTER: Abandoned Children — własny klient OGRE/CEGUI

- Sprawdzone 2026-11-18: Steam AppID 470310, Windows x64, build 25474262.
- Analiza i pakowanie na Linux; gra przez Proton, nie natywny build Linux.
- Natywny ProtoLion, OGRE/CEGUI/Lua, nie Unity/.NET/IL2CPP.
- Autor nie uruchamiał gry. Użytkownik zgłosił po RC1 problem powrotu do polskiego po zmianie języka; poprawiony selektor (RC2), review G4 (RC4) oraz banery i grafiki (RC5) w runtime nadal **NIEPOTWIERDZONE**.
- Projekt: Troubleshooter_PolishTranslation, commit `d8f115c` (wydanie `0.1.0-rc5`, ocena jakości 9,5/10).

## Tekst i import

- Dwa .dic: Keyword 24 642, Text 28 863 rekordy. UTF-8 bez BOM, CRLF, 3 pola TSV.
- Zmieniać tylko pole trzecie; stabilny klucz to typ słownika + #ID.
- keymap.dkm: wiele aliasów może wskazywać ten sam rekord; nie gubić wystąpień.
- Zachować CEGUI persistent tags, zmienne $...$, printf, metadane i kolejność tokenów.
- tools/dictionaries.py validate/integrate-pilot kontroluje format i readback na kopiach.
- Package/index: AES-CBC → ZIP → XML; 78 028 wpisów raw/zip/encrypted_zip.
- tools/integrate_assets.py zapisuje wspólny indeks fontów/Lua/XML i ponownie odczytuje wynik.
- Nie uruchamiać później starego integrate_fonts.py: zastąpi wspólny indeks wersją tylko fontową.
- tools/native_xml.py zmienia tylko dwa przyjęte Value, pozostałe bajty chronione.
- Samo strings/PL==EN nie dowodzi braku przekładu ani widoczności napisu w grze.

## Fonty i język

- NotoSansCJKkr Medium/Black, CEGUI FreeType; pierwotnie 4/18 polskich liter.
- CFF ma 65 535 glifów: użyto 14 pustych niekodowanych/niereferencjonowanych slotów.
- Zachowano stare kontury/metryki/layout/UVS; zmieniona rodzina Troubleshooter PL Sans, OFL.
- Fonty ocenione offline i zaakceptowane przez użytkownika; to nie test gry.
- Osobny pol dodaje Dictionary/pol i wpis locale_setting, lang=pol, base_lang=eng.
- Nie nadpisuje eng; obsługa przez klienta i fallback utility **NIEPOTWIERDZONE**.

## Pierwsze RC i instalator

- 0.1.0-rc1: 16 plików integracji, ZIP ok. 34,44 MiB, 24 pliki łącznie z instalatorem/licencją.
- Użyty szablon copy-installer, nie nowy instalator od zera; jawne dodatkowe licencje w generatorze.
- Python 3.12.3, Bash 5.2.21; do fontów/obrazu wspólny venv: fontTools 4.66.1, Pillow 12.3.0.
- Testy szablonu na Linux: 23 poprawne, 4 Windows pominięte.
- Końcowy ZIP: instalacja/ponowienie/obca zmiana/odinstalowanie bez payloadu, kontrola backupów.
- Sprawdzono błędny/dodatkowy/brakujący payload, symlinki, blokadę, rollback po błędzie podmiany.
- Detekcja Steam testowana w izolowanym HOME z AppID/build i dodatkowymi bibliotekami.
- Readback z ZIP i sztucznej instalacji: słowniki zgodne z PL, 10 zasobów Package zgodnych z oczekiwanymi.
- Windows/PowerShell i rzeczywisty Steam Deck/Flatpak niewykonane; sukces Bash nie dowodzi tych platform.
- 2228 odciskowanych originals/wejść instalacji bez zmian; prawdziwej gry nie instalowano/uruchamiano.
- Audyt KO/layoutów/Lua/obrazów i części binarek nadal otwarty; RC nie jest dowodem pełnej lokalizacji.
- Header Steam 616×353 zachowany osobno; kwadrat wymaga AI rozszerzenia tła, brak generatora nie blokował ZIP.

## Lekcja selektora języków i instrukcji — RC2/RC3

- Zgłoszenie użytkownika po RC1: po przejściu z polskiego na inny język nie można wrócić do polskiego.
- Nie był to zajęty angielski slot: RC1 miał Dictionary/pol i locale pol/eng, ale zabrakło pozycji w UI.
- Dowód statyczny: client_option.lua → OptionInitializerLang ma stałą listę 10 języków, potem GetModLang() i distinct() po kodzie.
- Sam wpis w locale_setting.xml nie dopisuje zwykłego niestandardowego języka do tej listy; RC1 nie rejestrował moda GetModLang.
- RC2 dodaje jedną pozycję `{ "pol", "Polski" }` przed istniejącymi, bez zmiany innych slotów i przepływu zapisu języka.
- Walidator usuwa tę dokładną wstawkę tylko przy pojedynczym anchorze i porównuje pozostałe bajty z oryginałem.
- Test statyczny zachowuje wszystkie 10 oryginalnych pozycji; brak/duplikat/błędny kod/przemianowanie eng/obca zmiana kodu są odrzucane.
- Readback końcowego ZIP potwierdził pojedynczy wpis pol. Względem RC1 różniły się tylko Keyword, spakowany client_option.lua i indeks; w indeksie jeden wpis.
- Test ZIP RC1 → ZIP RC2 → odinstalowanie na sztucznej grze zachował pierwsze backupy i przywrócił bajty.
- To NIE jest test przełączania w kliencie. Użytkownik powinien sprawdzić Polski → English → Polski oraz restart; brak potwierdzenia poprawki runtime.
- Lekcja ogólna: testuj nie tylko start z nowym językiem, ale też jego ponowny wybór po wyjściu na inny język.
- Instrukcję gracza wypełniaj według centralnego `package/templates/CZYTAJ_MNIE.txt`: te same sekcje, krótki zakres, platformy, odinstalowanie, wymagane licencje i stopka autora.
- Nie zastępuj wzoru długim raportem technicznym; szczegóły testów i historia RC należą do docs/PAKOWANIE.md.
- RC3 zmienia układ instrukcji na żądanie użytkownika; payload ma pozostać bajtowo identyczny z RC2, bez ponownego importu.
- Samą poprawkę instrukcji włączaj przez generator do nowego wersjonowanego ZIP, nie tylko do pliku źródłowego i nie przez ręczne poprawianie starego archiwum.

## Runda G4, banery CEGUI/Lua i grafiki samouczka — RC4/RC5 (2026-11-17)

- **Audyt G4 (`fix214`–`fix221`, +125 podmian; łącznie 221 tabel / 1193 podmian):** weryfikacja płci mówczyń bez tagu `[!speaker:...]` na podstawie `Objectinfo.xml` (`AgeType="Woman"`), `Sentence/*.xml` i kolumny `KO`; ujednolicenie gatunków (`bicron`, nieodmienne `draki`/`dorori`), toponimów (`Popielny Port`), celów misji i tytułów DLC oraz naprawa typografii myśli wewnętrznych (`„…”`). Przebudowany glosariusz w `glossary/references/troubleshooter-abandoned-children.md` (7 sekcji tematycznych).
- **Stylizowane banery bojowe (`HemiHead`):** napisy typu `NOW PLAYING...`, `MISSION COMPLETE`, `TEAM MEMBERS`, `DATA UPLOAD` nie są teksturami, lecz tekstem w `CEGUI/datafiles/layouts/*.layout` (`tools/native_layouts.py`, 18 plików, 23 etykiety) i skryptach `.lua` (`tools/extra_text.py`, rozszerzone do 12 plików, 26 literałów + `pol`/`Polski`). Font gry `hemiheadbdit.ttf` zawiera natywnie wszystkie 18 polskich liter.
- **Zlokalizowane grafiki (`LocaleImage.xml`):** 19 plików `GuideTrigger/SystemGuide_*_eng.{jpg,JPG}` (`640×360 RGB JPEG`) wygenerowanych deterministycznie w `tools/patch_images.py` (3× supersampling, fonty `NotoSansCJKkr-Medium/Black.otf` i `hemiheadbdit.ttf`, zachowane znaczniki `[1]`/`[2]`/`[3]`). Gdy napis EN nachodził na ramki (`ResearchMainMaterial`, `ResearchProcess`), czyste tła pasków pobrano z wersji koreańskiej (`kor`), gdzie napis był krótszy. Karta biznesowa `Loading_AlbusRoom_namecard_eng.jpg` nie wymagała tłumaczenia.
- **Paczka RC5:** `tools/integrate_assets.py` zintegrował **52/78 028** wpisów `Package` (12 Lua + 18 `.layout` + 19 JPG + 1 XML + 2 fonty) z poprawnym readbackiem; `Troubleshooter_PL_0.1.0-rc5.zip` (38 308 657 B, 58 `GameFiles`, 66 plików w ZIP). Testy `tools/test_package.py` przeszły na sztucznych drzewach; test w uruchomionej grze, na Windows/PowerShell oraz Steam Deck/Flatpak nadal **NIEPOTWIERDZONE**.

