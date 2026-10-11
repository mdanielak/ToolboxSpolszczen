# Eastward — MOAI/Lua, fonty i granice potwierdzenia

## Warunki i źródła (2026-10-07)
- Steam AppID 977880, build referencyjny 13400350; gra Windows x64, prace i testy instalatora na Linux. MOAI/Lua 5.1 potwierdzone ciągami i RTTI lokalnego EXE; Gii pozostaje hipotezą.
- Źródło: projekt `Eastward_PolishTranslation`, `docs/FONT.md`, `docs/ENGINE-CASE.md`, `docs/PAKOWANIE.md`, bieżący `docs/POSTEP.md`, narzędzia poniżej i zapisane wyniki. Starsze sekcje opisują stan historyczny, nie obecną instalację.
- Narzędzia autora: Python 3.12.3, Pillow/FreeType, systemowe libzstd/liblz4 i objdump; fontTools 4.66.1 w lokalnym `work/font-env`, Go 1.27.1 w projekcie. Lokalna instalacja narzędzi odbyła się za zgodą.

## Tekst i import
- `.g`: magic uint32 LE `0x6a37`, liczba wpisów, nazwy NUL i cztery uint32 LE (offset, tryb, rozmiar raw, packed); sprawdzone tryby 0 raw i 2 Zstandard. Nieznany tryb oznacza odmowę.
- `config/asset_index` mapuje logiczne nazwy na hashowane zasoby. `locale.g`: 135 payloadów, 17 tabel EN / 13 492 wpisy, 12 894 zmienione wartości; PL zastępuje English. To nie pomiar pokrycia całej gry.
- `tools/gpack.py` zachowuje niezmienione skompresowane payloady; byte-identical roundtrip przed edycją i ponowny odczyt wszystkich payloadów po imporcie sprawdzono.
- Komendy z katalogu projektu, z czystą bazą: `python3 tools/gpack.py export work/original/content/game/locale.g work/en/locale`; `python3 tools/gpack.py import work/original/content/game/locale.g translation/locale --output work/integrated/content/game/locale.g`.
- `python3 tools/check_locale.py` kontroluje literalną gramatykę, ID, szkielet, kolejność tokenów/escape i `$(...)`; nie zastępuje interpretera Lua (niedostępny). Źródło ma literalne 0x1d: dziel po `\n`, nie przez `splitlines()`.
- Narzędzia autora używają wielu `assert`: nie uruchamiać ich z `python -O`; nie przenosić takiej wyłączalnej walidacji jako zabezpieczenia instalatora.

## Font dialogowy: atlas, nie obecność TTF
- `font/Dialog_en.stylesheet` → `font/en/PixelOperator.fnt`; deskryptor `1579e05ecb12c339177083f481e227f1`, atlas PGF `d11a88ad4c5e632b960927b559a60522`. Powiązanie statyczne, bez śledzenia renderera.
- Oryginał miał tylko ó/Ó spośród PL. `python3 tools/patch_font.py` dodaje 16 glifów do wolnych miejsc atlasu 128×128 i deskryptora; zachowuje 238 starych glifów, ich piksele/metryki i rozmiar atlasu.
- PGF zawiera RGBA/LZ4; lokalny zapis zachowuje nagłówek i aktualizuje rozmiary. Sprawdzono roundtrip pikselowy, odczyt po imporcie i niepustą alfę 18/18 PL. Wzorzec formatu: EastwardExtractor `PGFArchive.cs`, commit `4fb312610a9873cc4198cb5140a8435ea25bfebf`.
- Comicoro odrzucono mimo obecnych PL: brakowało interpunkcji ASCII. Zastępnik musi pokrywać również znaki źródłowe. Użytkownik zaakceptował próbkę offline; nie jest to samodzielny dowód ładowania PGF przez grę.

## Fonty menu: osobny kontener i ograniczenie CFF
- Screeny użytkownika po RC1 pokazały prostokąty zamiast ś/ł/ć/ź/ż/Ź/Ę przy widocznych ó/ń. Naprawa atlasu dialogów nie naprawiła menu.
- `ttf.g` zawiera Noto Sans CJK SC Regular/Bold/Black i Source Han Serif CN Medium, z PL tylko ńóŃÓ. `Noto.stylesheet` wskazuje Regular, `ui.stylesheet` Black; zgodność objawów nie oznacza śledzenia każdej sceny w runtime.
- `work/font-env/bin/python tools/patch_ui_fonts.py` uzupełnia 14 liter w każdym kroju. Noto ma już 65 535 glifów: wykorzystano tylko puste sloty bez odwołań cmap/UVS/layout. Serif pozwala dopisać sloty. Sam brak w cmap nie wystarcza do uznania glifu za wolny.
- Kontury baz i akcentów pochodzą z istniejących glifów; ogonki/kreski dodano. Zachowano istniejące kontury, cmap, metryki i bajty tabel layoutu; slot przejmuje właściwy CFF FD/private dictionary i konwencję szerokości bazy.
- Kierunek dodanego konturu CFF musi być zgodny z zewnętrznym konturem litery: przeciwnie skierowana kreska w miejscu przecięcia potrafi wyciąć dziurę zamiast dodać wypełnienie.
- Pierwsze małe „ł” Serif było zbyt ciężkie: szerokość bbox „I” obejmuje szeryfy i nie jest grubością trzonu. Cieńsza, bardziej stroma i wyższa kreska bez lewego nawisu została zaakceptowana; advance 329 zachowany, LSB zmieniono z -25 na 30.
- Rodziny przemianowano na Eastward PL Sans/Serif, zachowano copyright/OFL, licencja w paczce. Ponowny odczyt: 18/18 PL w czterech OTF, 4/8 payloadów ttf.g zmienione, ponowny eksport zgodny z overlay.
- Rendery FreeType/Pillow i poprawione „ł” zaakceptowane przez użytkownika. Późniejsze screeny RC2 pokazują ę/ó/ź w dialogu oraz Ń/ń w menu/opisie: dowód użytkownika tylko dla widocznych znaków/scen, nie dla całego fontu ani wszystkich ekranów.

## Glify nie rozwiązują łamania słów ani tekstów na bitmapach
- Screeny RC2: podziały „si|ę”, „sięgaj|ącą”, „księż|niczkę”. Nie zastępować diagnozy globalnej skracaniem pojedynczych zdań. Znikająca końcówka powiadomienia pozostaje niewyjaśniona (font/clipping/animacja).
- Lokalny MOAITextSimpleShaper używa klasyfikatora RVA `0x3895f0`; tabela RVA `0x7dd180` ma 59 pozycji i z PL tylko ó/Ó. Inne PL trafiają do klasy 5 zamiast łacińskiej 1. To analiza lokalnego EXE, nie założenie na podstawie publicznego `!isalnum` ze starszego MOAI.
- `tools/diagnose_wrap.py` i `tools/patch_wordbreak.py`: źródłowy EXE SHA256 `a75ab32b074ddc49441cc5f1912294b306b45b924e6000044b633c57fe7011c9`; inne źródło niedopuszczone. Nowa sekcja read-only `.plwrap` zawiera 59 starych + 16 PL, zmieniono operand tabeli i nagłówki PE/checksum, bez dodawania kodu wykonywalnego.
- Odczyt PE/objdump i model U+0000–U+10FFFF wykazały dokładnie 16 zmian klasyfikacji. Wynik EXE SHA256 `8efb4c12cddc2a8458ef62527d5ce9b64f7fa55b8f0aec42fe06df53eda6cef7`. Działanie patcha, uruchomienie EXE i layout w grze **NIEPOTWIERDZONE**; nie przenosić adresów na inny build.
- Tytuły rozdziałów to 19 pixmap PGF w gfx.g (`texture/ui/ChapterTitle/en/`), nie wpis `prelude_text`. `tools/patch_chapter_title.py`: wymiary zachowane, 19 roundtripów RGBA i import 19/986; zaakceptowana próbka offline, runtime **NIEPOTWIERDZONE**.
- Trzy teksty Logo.scene są poza locale.g, równocześnie w JSON i packed MessagePack. `tools/patch_startup.py` zmienia obie postacie, 2/647 payloadów ui.g; readback zachowuje pozostałe pola. Regular/Bold już poprawione; render offline nie potwierdza layoutu silnika.

## Instalator i zakres dowodów
- RC4–RC6 mają te same sześć wyników/delt: locale/font/ttf/gfx/ui.g oraz EXE. Bazą są zweryfikowane `work/original`, nie spolszczona instalacja. Właściwa gra ma RC4; RC6 zbudowano i testowano tylko na kopiach.
- RC6: statyczny helper Go Linux amd64, Windows PowerShell/.NET; gracz nie potrzebuje Python/Go. Źródła zostają w projekcie, ZIP zawiera wymagane licencje. Adaptacja Bloomtown RC8 nie przejęła zgody na obce źródła ani słabszej walidacji PS1.
- `tools/installer/go/main.go`: pełny preflight, odrębne kopie backupów publikowane bez nadpisania, ponowna kontrola źródeł, bariery trwałości i pomijanie zgodnych wyników. Znane tmp usuwa przez unlink po kontroli, nie truncate (hardlink może wskazywać backup). Nie jest to transakcja całej paczki.
- Istniejący log `work/test-Eastward_spolszczenie_0.1.0-rc6/wynik.txt` kończy się PASS: cykl sześciu plików, ponowienia, odmowy, migracje RC1–RC5/powrót, symulowane Steam/Flatpak/XDG, PATH bez Python/Go, tmp/hardlink/symlink/blokada. Po późniejszej redakcji README sprawdzono CRC i niezmienność pozostałych 21 plików, nie ponawiano smoke.
- Windows/PowerShell, rzeczywisty Deck/SD, awaria zasilania, nowe plansze/EXE i pełne pokrycie fontów/grafik/skryptów **NIEPOTWIERDZONE**. Ten zapis powstał z przeglądu źródeł i istniejących dowodów, bez ponownej instalacji, uruchamiania gry lub kosztownych testów.

## Uzupełnienie 2026-10-09 — Earth Born / 0.2.0.-rc1
- Puste pola przy „Atak” na screenie testera: MenuCommands w scene.g ma gridSize 48×16. Statyczny łańcuch `ui/main/MRPG.ui_style` → MRPG_en.stylesheet → Pixel Operator 16; glify PL obecne. Metryki z kerningiem: „Przedmiot” 53 px, „Umiejętność” 62 px. Przepełnienie jest silnym tropem, nie potwierdzoną obserwacją renderera.
- `getTopCommands` w skrypcie `023daebaf1cb20080284ac3b9bde895c` odwołuje się do MRPGString.xls/Menu. W tabeli `9314a22a166ddd1bad2f4ea5e5f411d5/en` zmieniono tylko Menu/msg::item i msg::skill na zaakceptowane „Przedm.”/„Umiej.” (42/31 px), zachowując oryginalne `\n`. Podobne UI/content::item/skill bez zmian. Walidacja/import/readback: dwie wartości w jednym payloadzie; runtime **NIEPOTWIERDZONE**.
- Użytkownik jawnie wskazał gotową RC16 jako wzorzec nowego instalatora. Nie jest zgodna z dawnymi źródłami RC10: automatyczna aktualizacja z backupu, [T/n] (Enter/T tak, EOF nie), wyłączone SHA EXE, po zgodzie nieznane źródło i wynik o niereferencyjnym SHA. Zachowano na polecenie, z ostrzeżeniem: nie jest to potwierdzenie zgodności innych buildów ani zalecana kontrola integralności EXE.
- Źródeł Go RC16 nie dostarczono. `tools/build_rc16_release.py` wymaga zachowanego dawcy (SHA helpera przypięty), podmienia jedynie równej długości metadane/baner w niewykonywalnym segmencie. Sprawdzono bajtową niezmienność segmentów wykonywalnych; logika PS1 i wrappery również zachowane. To ograniczone ponowne użycie binarki, nie kompilacja ani test starych źródeł.
- 0.2.0.-rc1: pięć delt identycznych z RC16, nowe locale.g. Linux końcowego ZIP PASS: instalacja/ponowienie, cofanie bez GameFiles, upgrade RC16 i nadpisanie z backupów, zachowane pierwsze backupy/inode/mtime, ścieżki ze spacjami/rozbite argumenty/cytowana odpowiedź, N/EOF bez zmiany zasobów, Enter na obcym źródle i późniejsze odtworzenie rzeczywistego źródła, odmowa uszkodzonego payloadu. Log `work/test-Eastward_spolszczenie_0.2.0.-rc1-run2/wynik.txt`; bez Python/Go w PATH odbiorcy. Nie wykonano Windows, gry, SD, awarii zasilania ani wymuszonego rollbacku. Stary smoke RC10 nie dowodzi zachowania RC16.
