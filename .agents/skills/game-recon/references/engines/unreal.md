# unreal

Rozpoznanie: Engine/, Content/Paks/, .pak/.utoc/.ucas. Szukaj .locres i systemu lokalizacji przed edycją assetów. Dopasuj narzędzia do wersji UE; IoStore różni się od zwykłego pak. Nie obiecuj ekstrakcji zaszyfrowanych zasobów bez dostępnych uprawnionych danych. Sprawdź composite fonts, font assets i fallback. Przypadek każdej gry wymaga osobnego sprawdzenia montowania paczki.

## Doświadczenia z projektów (UE 4.27+):
- **Podwójny rurociąg tekstów w IoStore:** W nowszych grach UE4/UE5 teksty UI i menu mogą pochodzić z `GameText.locres`, ale napisy filmowe (LevelSequence/Bink) oraz popupy samouczków bywają odczytywane bezpośrednio z tabel `DataTable` (`DT_TextTable_<KULTURA>.uasset`) w kontenerach IoStore (`.ucas`/`.utoc`). W takim wypadku konieczne jest wygenerowanie łatki `_P.utoc` i `_P.ucas` (oraz redundancja w `_P.pak`), inaczej filmy i samouczki pozostaną w języku angielskim.
- **SourceStringHash w Locres v3:** Silnik weryfikuje zgodność skrótu źródłowego ciągu (`HashString(*InSourceString) == Entry->SourceStringHash`). Ustawienie hasha na `0` (jako rzekomy wildcard) powoduje odrzucenie tłumaczenia przez Slate i wyświetlanie surowych kluczy w menu (`menuitem_mn_continue`). Zawsze należy zachowywać autentyczne hashe z metadanych.
- **Sztywne sloty UI:** Wiele konsolowych i jRPG-owych interfejsów na UE posiada sztywne szerokości kontrolek i slotów (np. zakładki akcji, przyciski z ikonami klawiszy). Długie polskie słowa mogą nakładać się na sąsiednie elementy lub wchodzić pod ikony przycisków — należy dobierać zwięzłe, naturalne synonimy (np. *Zapasy* zamiast *Przedmioty*, *Odwrót* zamiast *Ucieczka*).
- **Dekompresja Oodle na Linuksie:** W skryptach Pythona czytających `.pak` / `.ucas` spakowane Oodle nie zakładaj wyłącznie `ctypes.WinDLL` + `oo2core_8_win64.dll` — na Linuksie `ctypes.CDLL` z `liboo2corelinux64.so.9` pozwala w pełni wyekstrahować zasoby i zbudować paczki (zob. `romancing-saga-2-revenge-of-the-seven.md`).
- Zobacz szczegółowy przypadek: `cases/romancing-saga-2-revenge-of-the-seven.md`.

## Przypadki (indeks: `cases/INDEX.md`)
- `cases/dragon-quest-iii-hd-2d-remake.md` — UE4.27 Pak v3 + AES-256 + 116 tabel DataTable (brak Locres); natywne fonty PlantinMTPro z pełnym PL; makra płci `<IfGender_HERO>` i solo `<IfSolo>`.
- `cases/queens-domain-demo.md` — UE4 Pak v11 + Locres; font menu to Rockwell, nie Codec (korekta).
- `cases/ender-lilies.md` — UE4.26 Pak v11 + IoStore; Locres v3 (`StringTables` `en` + `en-US`, `Subtitles`); `FOT-PearlStd-L.ufont` (CFF CID-keyed) + `OgonekFix` z kaligraficznym ogonkiem.
- `cases/ender-magnolia.md` — UE5 Pak v11 (Oodle) + IoStore; Locres v3 (`Game` + `Event` `en-US`, 4005 wpisów z `Game/ab` + 12 SRT); `FOT-PearlStd-L.ufont` (CFF CID-keyed, klasyczne ogonki CFF od zera + skrócone kreski `ć ń ó ś ź`).
