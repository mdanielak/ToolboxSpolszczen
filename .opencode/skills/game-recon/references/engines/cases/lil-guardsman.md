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
