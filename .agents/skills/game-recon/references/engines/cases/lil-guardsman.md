# Lil' Guardsman — Unity, przypadek z 2026-10-13

- Steam AppID 1924360, lokalny build 14059021; Windows x64 zainstalowany na Linux pod Steam/Proton (bez próby uruchomienia). Unity 2021.3.29f1, Mono, Addressables 1.19.19, YarnSpinner.Unity 2.2.4.0. Dowody w projekcie: `ANALIZA.md`, `docs/EKSTRAKCJA.md`, `docs/FONT.md`, `docs/PAKOWANIE.md`, `docs/POSTEP.md`.
- Tekst Yarn: `_stringTable` w MonoBehaviour bundle/scen i zasobów głównych; locale `en`, `es-MX`, `de-DE`, `zh-CN`. Za zgodą użytkownika PL zastępuje `de-DE` pod nazwą „Polski”. `en` i `RawUntranslatedText` pozostają nietknięte: drugie pole służy też logice komend i identyfikacji mówców.
- Eksport: `tools/extract.py`, następnie `tools/recover_main.py`; 115 tabel EN, 11 832 unikalne lineID i 13 477 wystąpień. Ten sam ID bywa w kilku tabelach; sprawdzono zgodność EN, tłumaczenie propaguje się po ID. 100% tych tabel nie oznacza 100% tekstów gry: prefabrykaty, grafiki, inne fonty i kandydaci w IL wymagają kwalifikacji.
- Problem: okrojony typetree `resources.assets` nie wystarczał do zapisu. Schematy klas odzyskano z bundle **tego samego buildu**; bajtowo potwierdzono round-trip 239 obiektów. W UnityPy 1.25.4 `get_raw_data()` starego ObjectReader po `save_typetree` może czytać stary strumień: porównywać bajty zwrócone przez zapis i ponownie otworzyć plik wynikowy.
- Próbka 24 ID/48 wystąpień: `tools/sample_import.py`; walidacja w `tools/translation_check.py` obejmuje ID, kolejność, tagi, prefiksy i placeholdery. Ostateczna integracja `tools/integrate.py` na kopiach sprawdza EN, brakujące locale, ponowny odczyt i niezmienione pozostałe obiekty. Użytkownik zatwierdził próbkę **offline**, nie test w grze.
- `tools/catalog_patch.py`: dla 110 zmienionych bundle odtwarza CRC32 nieskompresowanych bloków UnityFS i rozmiar źródła, aktualizuje CRC/rozmiar, cache hash jako MD5 wynikowych bajtów oraz przesunięcia rekordów. Sprawdzono 8916 rekordów i 22 699 wpisów katalogu. MD5 nie jest rekonstrukcją hasha pipeline'u Unity; nie wyłączać CRC.
- W `tools/patch_labels.py` punktowo zmieniono na kopii DLL `Deutsch` na `Polski` i `N/A` na `—`; nie tłumaczono masowo `ldstr`, bo część literałów to klucze techniczne lub teksty o nieustalonej osiągalności.

## Fonty: diagnoza i poprawka na kopiach

- Etykiety menu i sześć HUD dialogowych powiązano przez PPtr z TMP i osadzonymi źródłami w `deduplicated_fonts_assets_fonts.bundle`; dodatkowa kopia Boogaloo leży w `sharedassets0.assets`. ABeeZee Regular/Italic miały po 6/18 liter PL w źródłach, Boogaloo 8/18. Istniejące tablice TMP miały jeszcze mniej: regularny/Boogaloo tylko ó/Ó, kursywa żadnej. Noto Sans jako fallback miał 18/18, ale mógł mieszać kroje; samo źródło TTF/OTF ani fallback nie dowodzą działania aktywnego TMP.
- `tools/font_patch.py` dopisał do źródeł ABeeZee CFF/OTF po 12, do Boogaloo TTF 10 brakujących glifów. Łączy kontury baz i akcentów; dla tej rodziny ABeeZee tworzy własny ogonek. Zachowuje dawne indeksy glifów, kontury i metryki poziome; sprawdza Unicode→indeks glifu dla wszystkich 411 dotychczasowych mapowań TMP. Pochodne otrzymały nazwy LG Dialogue PL / LG Dialogue Italic PL / LG Menu PL; copyright i SIL OFL 1.1 zachowano w metadanych i dokumentacji licencji.
- Cztery TMP są Dynamic i wskazują naprawione źródła; włączono MultiAtlas dla trzech w bundle **i czwartej kopii Boogaloo w `sharedassets0.assets`**. Pierwsza próba pominęła tę czwartą kopię (`work/font-fixed-incomplete-1`); nie używać jej. Gdy kopia głównego assets nie ma zewnętrznego MonoScript, schemat dobierać z odpowiadającego obiektu oryginału.
- Ponowny odczyt zapisanych kopii potwierdził 18/18 PL w źródłach, 411 starych mapowań i niezmienność pozostałych obiektów (bundle: 6 zmian/148; główne assets: 2/223). Podgląd Pillow wykonano **z ponownie odczytanych źródeł**, nie z TMP/Unity. Użytkownik zaakceptował wygląd próbki offline 2026-10-12; wcześniejszy podgląd mieszał kroje z fallbackiem. Narzędzia: UnityPy 1.25.4, fontTools 4.66.1, Pillow 12.3.0.
- **NIEPOTWIERDZONE w grze:** generowanie SDF i rozszerzanie atlasów, maski/materiały, zawijanie UI, inne kroje oraz działanie slotu „Polski”. Nie przenosić geometrii ogonka ani ustawień na inne rodziny bez osobnych prób.

## Wydanie i granice potwierdzenia

- `work/combined-17` scala 113 zmienionych plików; RC `0.1.0-rc1` obejmuje 11 832/11 832 wyeksportowanych ID i 13 477/13 477 wystąpień, lecz review i teksty poza tabelami nie są skończone. Zgodność ZIP, hashy, katalogu, EN/PL dnia 8 i próba instalacji/cofnięcia w sztucznym katalogu Linux przeszły offline; Windows i Steam Deck nieprzetestowane.
- Na **wyraźne polecenie użytkownika** zainstalowano RC1 w rzeczywistej grze 2026-10-13. Instalator zgłosił 113/113; osobne porównanie hashy potwierdziło 113/113 payloadów i 113 zachowanych kopii stanu zastanego w `.lil-guardsman-pl/`. To dowodzi zapisu plików, **nie** działania gry: gry nie uruchomiono. Kopii stanu nie usuwać; nie instalować kolejnej wersji na podstawie zgody dotyczącej RC1.
- Interpreter użyty przez autora pochodził z istniejącego środowiska sąsiedniego projektu (`python -B` z UnityPy/fontTools/dnfile/dncil/Pillow); systemowy Python nie miał UnityPy. Graczowi wydanie kopiujące oferuje Bash/PowerShell bez Pythona; faktycznie sprawdzono Bash/Linux, nie Windows/Steam Deck. Komendy i dokładne ścieżki wejść: skrypty `tools/`, `docs/EKSTRAKCJA.md` i `docs/PAKOWANIE.md` projektu, bez uruchamiania ich przy zapisie tej notatki.

Przykład potwierdzonego sposobu wywołania z katalogu gry (interpreter `$PY` musi mieć UnityPy i zależności; nie ponawiać importu w istniejącym katalogu wynikowym):

```sh
"$PY" -B LilGuardsman_PolishTranslation/tools/sample_import.py
```

W tym projekcie `$PY` oznacza istniejący interpreter sąsiedniego projektu Beacon Pines; patrz `docs/EKSTRAKCJA.md` po rzeczywistą ścieżkę. Powyższa komenda nie była uruchamiana ponownie podczas zapisu lekcji.

## Uzupełnienie 2026-10-14 — fonty specjalne i wydanie 0.2.0-rc1

Powyższe ograniczenia i stan RC1 są historyczne. Build/platforma pozostają te same; poniżej rozdzielono dowody użytkownika, kontrole offline i instalację. Nie przeprowadzano dodatkowych testów podczas zapisu lekcji.

### Diagnoza potwierdzona, nie przypuszczenie o całej grze

- Screenshoty użytkownika po RC4 pokazały obcy krój „ó” w „Dekret królewski”, gładkie „Ś” na ekranie LCD oraz `Mrs. Abernathy`. To dowód tych ekranów, nie pełnego działania UI, fontów lub wszystkich scen.
- PPtr `RoyalWritTitle` i jego `Dropshadow` z `hud_assets_royalwrithud.bundle` wskazują **Kingthings Calligraphica Light**, TMP 5743194587462873006. `HintText` w `resultsscreenmidturnhud` i `resultsscreensimplehud` wskazują **Elektra**, TMP 1412956627772008903. W obu przypadkach źródło jest we wspólnym bundle fontów, nie w dotychczas naprawionych ABeeZee/Boogaloo.
- Audyt rzeczywistego payloadu RC4: źródła Light i Italic mają 0/18 PL, Regular 16/18 (brak ś/Ś), Elektra 4/18 (łóŁÓ). Zapisane character tables: odpowiednio 0, 0, tylko Ó, tylko ó; wszystkie cztery TMP Dynamic, MultiAtlas wyłączony, fallback Noto Sans. Brak znaku w samej tabeli dynamicznej nie dowodzi błędu; brak w źródle wymaga innego źródła/fallbacku.
- Sprawdzono 256 dawnych mapowań TMP tych czterech krojów: istnieją indeksy w glyph table, a dla znaków w źródłowym cmap indeksy są zgodne. Badano też `„”’…–—!?.,:;()[]«»%0123456789`: Light nie ma „…–—«», Italic „–—«», Regular „; Elektra ma cały ten zestaw. Dostępne badane znaki mają niepuste kontury. Nie oceniano całych atlasów w rendererze.
- Nie rozszerzono Kingthings: ogólny `kingthingsEULA.txt` Kevina Kinga (2009), znaleziony w archiwum Exeter, zawiera „Please do not change my original font files (.TTF).”; towarzysząca lista obejmuje Calligraphica/Light/Italic. Dla właściwej Elektry Samy Halima (`dafont.com/elektra-sh.font`, nie inna Elektra) etykieta „100% Free”, ZIP i metadane nie dostarczyły wyraźnej zgody na pochodną. Nie utożsamiać darmowego pobrania z prawem modyfikacji.

### Rozwiązanie przygotowane i sprawdzone OFFLINE

- Użytkownik wybrał zamienniki OFL; wygląd podglądu zaakceptował 2026-10-14. **Almendra Regular** zastępuje użycie Light; **LG LCD PL** to statyczna odmiana Doto z osiami ROND=0, wght=600. Źródła z Google Fonts, licencje i hashe w `translation/fonts/README.md`; Almendra osadzona bez zmiany TTF, pochodna Doto przemianowana, autorstwo/OFL zachowane.
- `tools/special_font_patch.py` dodał dwa nowe osadzone obiekty Font i przepiął tylko dwa udowodnione TMP. Wszystkie stare obiekty Font, w tym Kingthings, Elektra oraz wcześniejsze poprawki głównych fontów, zachowano bajtowo. **Regular i Italic Kingthings nie zostały naprawione.** Nie udowodniono kompletności niezależnych kopii w całej grze.
- Nie zachowano dawnych indeksów/atlasów dla nowego kroju: zmieniono metryki, wyczyszczono character/glyph tables, prostokąty zajętości, pary kerningowe i dwie tekstury Alpha8, ustawiono wolne prostokąty według statycznego IL `TMP_FontAsset.ClearFontAssetTables/ClearAtlasTextures` tego buildu; włączono MultiAtlas. Materiały, referencje tekstur i fallback zachowane.
- Świeży odczyt pliku potwierdził 18/18 PL i badaną interpunkcję/cyfry w obu nowych źródłach oraz poprawne referencje. Porównano wszystkie 150 obiektów bundle fontów: 4 zmienione istniejące (2 TMP + 2 atlasy) i 2 nowe źródła; pozostałe niezmienione. Podgląd Pillow wygenerowano ze źródeł odczytanych z zapisanego bundle.
- **Atlasy po resecie są puste, nie gotowe SDF. Dynamiczne wygenerowanie glifów w Unity, maski, autosizing, interlinia i wygląd w grze pozostają NIEPOTWIERDZONE.** To sprawdzony zapis próbki, nie uniwersalny lub runtime-potwierdzony przepis na wymianę TMP.

### Nazwa spoza tabel i granice wdrożenia

- Audyt 108 obiektów `DisplayName`: `Mrs. Abernathy` oraz techniczny `Mr. MSN Placeholder`; w tabelach PL brak Mr/Mrs/Ms. Domyślne `Ms. Abernathy` w prefabie wyników nie było właściwym źródłem: IL odczytuje `LilCharacter::DisplayName` i przekazuje do TMP. Nie tłumaczyć identyfikatorów ani placeholdera tylko na podstawie trafienia regexu.
- Po osobnej zgodzie na skutek we wszystkich językach zmieniono wyłącznie `Abernathy_Character/DisplayName` (pathID -1011946842959443025) na `Pani Abernathy`. Świeży odczyt 396 obiektów bundle potwierdził jedną zmianę pola, pozostałe pola/obiekty identyczne. EN i `RawUntranslatedText` w tabelach pozostają nietknięte; wspólne pole wyświetlania jest od nich niezależne.
- Integracja `tools/prepare_020_rc1.py` łączy zaakceptowaną próbkę z RC4 bez ponownego importowania tłumaczenia; `catalog_patch.py` sprawdza 112 bundle, 8916 rekordów i 22 699 wpisów. Komendy z katalogu repo: `"$PY" -B tools/special_font_patch.py`, następnie `"$PY" -B tools/prepare_020_rc1.py` (odmawiają nadpisania istniejących wyników).
- Budowa: `python3 -B package/installer/build.py --config package/config.json --payload work/combined-0.2.0-rc1 --readme package/CZYTAJ_MNIE.txt --output package/dist/LilGuardsman_PL_0.2.0-rc1`. Generator jawnie dodaje trzy licencje OFL poza `GameFiles`, nie tylko ręcznie do gotowego ZIP. Zachowano skróconą instrukcję użytkownika i podpis; headery poza ZIP.
- Na nowe polecenie użytkownika zainstalowano **0.2.0-rc1**: 3 podmiany (fonty, nazwa, katalog), 112 bez zmian. Niezależnie potwierdzono 115/115 plików gry/manifestu, 115 kopii stanu sprzed operacji, 114 zachowanych pierwszych backupów i nowy oryginał Abernathy. Testzip i porównanie 125 plików ZIP, hashe, AST Python, Bash syntax poprawne; testów Windows/Deck i nowego cyklu na sztucznym drzewie nie wykonano.
- Zachowano BĄKI z RC4 (tylko czerwone litery tekstury, wspólne dla języków); innych grafik nie tłumaczono. Pokrycie 115 tabel i ukończone review nie oznaczają pełnego spolszczenia całej gry.
- Środowisko autora: Python 3.12.3, UnityPy 1.25.4, fontTools 4.66.1, Pillow 12.3.0, dnfile 0.18.0, dncil 1.0.2, istniejący venv projektu Beacon Pines; bez instalowania pakietów i mieszania środowisk.
- Dowody: `docs/POPRAWKI-FONT-NAZWY.md`, `docs/FONT.md`, `docs/PAKOWANIE.md`, `work/font-special-audit/font-coverage.tsv`, `work/font-special-audit/tmp-reset-il.txt`, `work/font-name-trial/trial-result.json`, `work/combined-0.2.0-rc1/postinstall-check.json`. Użytkownik zapowiedział test 0.2.0-rc1, ale **nie przekazał jeszcze wyniku**; asystent nie uruchamiał gry.

