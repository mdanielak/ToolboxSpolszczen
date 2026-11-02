# Day of the Tentacle Remastered — Double Fine LPAK (rozpoznanie, 2026-10-16)

- Linux Steam, natywny ELF x86 32-bit `Dott` i `tenta.cle` (2 728 711 499 B); `Dott` ma symbole `lec`, `ScummResources`, `LocalizationImpl`. Nie jest to build Mono/IL2CPP ani dowód, że remaster pracuje na oryginalnym SCUMM. Oryginałów nie modyfikowano. Runtime NIEPOTWIERDZONE.
- `tenta.cle` ma magic `KAPL` little-endian (Double Fine LPAK), 2869 rekordów; po nagłówku są tablice hash, wpisy po 20 B, nazwy i dane. Wiersz rekordu: offset względem startu danych, offset nazwy, długość, długość packed, znacznik kompresji. W tym buildzie przebadane wybrane zasoby miały flag=0 i size=packed. Opis LPAK niezależnie potwierdza projekt `fleger/untangle` (MPL-2.0); projekt gry ma własny minimalny parser `tools/lpak.py`, bez kopiowania kodu narzędzia.
- `localization/en.uitext.info`: 807 par klucz EN / tekst, 40 525 B. `localization/en.speech.info`: 5721 rekordów po 32 B z kluczami nagrań/dialogami i komentarzem twórców, 519 506 B. Dostępne też wersje fr/de/it/sp i `localization/ClassicLoc.bin` (1 558 041 B; format LOC nieodszyfrowany). Brak luźnych tabel PL.
- Oba `.info` mają 32-bitowe wskaźniki względne do bajtowych stringów NUL; wartość wskazuje od pozycji *pola wskaźnika* (np. UI: pierwszy offset przy 4, treść przy 6460). Nie traktować wartości jako offsetu od początku pliku. `tools/locinfo.py` odtwarza EN bajt w bajt, również duplikaty i kody specjalne.
- Eksport `translation/en_ui.tsv`, `translation/en_speech.tsv` UTF-8, kolumny `id`, `context`, `en`; ID zawiera indeks wystąpienia, a kontekst oryginalny klucz. Czytać TSV przez parser CSV, bo niektóre wartości mają nowe linie. Dane latin-1 do bezstratnego mapowania bajtów 0x00–0xFF, **nie** jako gwarancja kodowania tłumaczenia.
- Mała próbka 3 UI + 3 dialogi wróciła do *kopii osobnych plików* `.info` i po ponownym odczycie dokładnie sześć stringów się zmieniło; `ó` = 0xF3. Próbki nie włożono z powrotem do kontenera LPAK. Próba pełniejszych PL liter w kodowaniu latin-1 odrzucona (`ż` niekodowalne), nie zamieniać na ASCII. Nie ma akceptacji użytkownika ani importu w grze.
- 191 plików `.font` o 8 rodzinach, oddzielne atlasowe `.ftx` (`FTX2`, np. gzip payload 131072 B). Pierwsza tablica 4161×u16 jest taka sama we wszystkich 191 i nie zawiera wartości Unicode 18 PL liter; nie potwierdza to samodzielnie mapowania glifów. Rzeczywiste kodowanie/font i relacje UI/dialog/tryb klasyczny NIEZNANE; nie wygłaszać deklaracji o obsłudze PL bez próbki i testu. Przed patchem sprawdzić licencję wykorzystanego fontu i metryki.
- Statyczne `strings -a Dott`: nazwy 5 języków, `DOTTSE_FORCE_ENGLISH`, klucze UI i nazwy zasobów. Nazwy języków są kandydatami tekstu poza tabelami; nie patchowano EXE w ciemno. `ClassicLoc.bin`, `root.scumm.xml`, `maniac/*.lfl`, hints i zasoby UI — niewyczerpany zakres; nie deklarować pełnego spolszczenia.
- Stan projektu: `Day of the Tentacle Remastered_PolishTranslation` w katalogu gry, `ANALIZA.md`, `docs/EKSTRAKCJA.md`, `docs/FONT.md`; bez paczki lub zatwierdzonej próbki. Python 3.12 stdlib do parserów; wspólny venv: Pillow 12.3.0, fontTools 4.66.1, UnityPy 1.25.4 (import sprawdzony, w tym etapie niepotrzebne).
- Bariera: dla pełnej diakrytyki potrzebne potwierdzenie kodowania w `LocalizationImpl`, atlasu + metryk i bezpiecznego importu do LPAK. Nie zastępować bariery tłumaczeniem tysięcy rekordów, jeśli nie ma działającej ścieżki próbkowej.

## Aktualizacja 2026-10-18 … 28 — od rozpoznania do RC3 (Linux + Windows/GOG)
Źródło: lokalne `docs/ENGINE-CASE.md`, `POSTEP.md` projektu. Runtime: częściowo — instalacje testowe
w grze wykonane (Linux 0.2.0/0.2.1/0.2.2-rc1), pełna ocena NIEPOTWIERDZONA.

### Format i integracja
- `tenta.cle` = Double Fine LPAK/KAPL (2869 rekordów po 20 B). Integracja: **dopisanie zmienionych
  zasobów na końcu + podmiana rekordów katalogu** (`tools/lpak.py`); reszta archiwum nietknięta.
- `.info` ma wskaźniki względne do pola wskaźnika; Latin-1 tylko do bezstratnego transportu bajtów.
- Tekst: UI 807 + speech 5721; ClassicLoc (tryb klasyczny) 6169 fragmentów / 5194 rekordy — zachować
  segmenty komend. Eksport TSV czytać parserem CSV (pola z nowymi liniami).
- Credits `.credits.xml` są binarne i wymagają **dwóch kodowań**: pole +4 remaster (UTF-8 w slotach
  Latin-1), +12 Classic (surowe bajty). `hints/objects.table.csv` też binarne, bez tekstu.
- Minimalny patch 18 B kopii `Dott` wybiera ClassicLoc dla English — tylko dla tego buildu.
- Patch SCRP wymagał przeliczenia rozmiarów, LOFF i wskaźników (660 odwołań, cele skoków).

### Fonty i grafika
- Osobne mapy PL dla remastera (`.info` v4) i Classic (CHAR C0–D1) — jedna mapa nie pasuje do obu.
- 21 par fontów remastera + 7 CHAR Classic, 18/18 PL; grubość akcentów skalować z krojem/rozmiarem.
- `FindFont` skaluje lub nie zależnie od flagi — lista żądań fontów nie dowodzi pokrycia UI;
  credits 1080p potrzebują dodatkowych rozmiarów niż dialog.
- Tekstury **MXT5 to nie DXT5:** kanały Co, Cg, opacity, Y — traktowanie jak alpha psuje kolor;
  sprawdzaj wszystkie mipmapy po zapisie. 145 napisów menu graficznego zintegrowanych.

### Wydania
- Linux: delty stałych zakresów (gzip) — `Dott` 18 B + rekordy LPAK i dopisane zasoby.
- 0.2.2-rc2-gog: osobny ZIP dla Windows/GOG; 0.2.2-rc3-full: pełna paczka (47 MB).
