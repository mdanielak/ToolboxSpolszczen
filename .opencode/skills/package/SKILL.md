---
name: package
description: Buduj proste paczki ZIP z instalacją i odinstalowaniem Windows/Linux/Steam Deck oraz krótkim CZYTAJ_MNIE; flow Beacon Pines RC5, delty w razie potrzeby.
---

# package

Używaj po integracji spolszczenia na kopiach albo przy przebudowie samego instalatora. Wynik: wersjonowany folder i ZIP, źródła generatora/instalatorów oraz krótki zapis faktycznych sprawdzeń. To procedura dla agenta, nie gotowy uniwersalny silnik patchowania.

Przed budową paczki załaduj `game-header-pl`. Jeśli grafiki już są, zachowaj je także przy nowym RC/review; nie generuj ich od nowa. Zostają w projektowym `package/` jako materiały do publikacji obok ZIP, nie payload gry. Brak grafiki nie blokuje pakowania.

Przeczytaj `references/installer-contract.md`, stosując części dotyczące wybranego sposobu instalacji. Prostym wzorcem układu i obsługi odbiorcy jest `references/beacon-pines.md`; dla delt pomocniczo `references/bloomtown.md`. To doświadczenia, nie gotowy kod dla każdej gry. Ścieżki tych materiałów są względem katalogu skilla.

## 1. Rozpoznaj wejście i zachowaj ustalenia

- Przeczytaj projektowe `ANALIZA.md`, `docs/POSTEP.md`, `docs/PAKOWANIE.md`, istniejący generator, instalatory i instrukcję najnowszego wydania, jeśli istnieją. Nowsza instrukcja poprawiona przez użytkownika ma pierwszeństwo przed starym szablonem; przenieś zaakceptowane zmiany także do źródeł generatora.
- Ustal nazwę/slug gry, wersję RC lub pełną, platformy/architektury, znaczniki katalogu gry, względne ścieżki zasobów, AppID/build Steam (jeśli potwierdzone), slot językowy, zakres, źródło oryginałów, wyniki integracji i aktualnie zainstalowaną wersję. Nie wpisuj identyfikatorów Bloomtown do innej gry.
- Oryginał, kopia integracyjna, najnowszy ZIP i aktualna instalacja to odrębne stany. Delty buduj z czystych oryginałów lub zweryfikowanych pierwszych backupów, nigdy ze spolszczonej gry.
- Przy zmianie wyłącznie instalatora użyj dokładnie sprawdzonego payloadu poprzedniego wydania, porównując go bajtowo. Nie uruchamiaj ponownie tłumaczenia/importu bez potrzeby.
- Respektuj zgody sesji: shell, pobieranie narzędzi, instalacja i wdrożenie wymagają odpowiednich uprawnień. Budowa ZIP nie jest zgodą na instalację w prawdziwej grze, commit ani push. Nie zmieniaj modelu, nie deleguj tłumaczenia.

## 2. Dobierz payload i wymagania odbiorcy

Preferuj najmniejszy wystarczający format: pliki moda/lokalizacji, dozwolone zmienione zasoby albo delty dla dużych archiwów. Nie dołączaj całej gry, EXE, backupów, zapisów, środowiska autora ani oryginalnych fontów bez podstawy licencyjnej. Sam format delta nie rozstrzyga praw do dystrybucji.

Dwa warianty, bez rozbudowy ponad potrzebę:

- **Kopiowanie plików — flow Beacon Pines RC5:** `GameFiles/` odwzorowuje względne ścieżki zasobów gry. Windows: `instaluj.bat` → `instaluj.ps1` (systemowy PowerShell 5.1+); Linux/Steam Deck: `instaluj.sh` z narzędziami systemowymi. Bez helpera Go, Pythona u odbiorcy ani pobierania zależności. Lista oczekiwanych plików i SHA256 payloadu jest wbudowana w oba instalatory; sama liczba plików nie wystarcza. Kopiowanie pełnych zasobów stosuj tylko przy dopuszczalnym rozmiarze i prawach dystrybucji.
- **Delty dużych zasobów — doświadczenia Bloomtown:** dodaj odtwarzanie i kontrolę każdej delty; na Linux można dołączyć statyczny helper np. Go. Python/Go mogą być potrzebne autorowi, nie odbiorcy. Dobierz i sprawdź architekturę helpera; wrapper SH nie zastępuje patchera.
- Windows uruchamiany przez Proton to nie natywny build Linux. Rozdziel ich payloady; nie kopiuj Windowsowego `winhttp.dll` do natywnego Linux.

Nie pobieraj nic podczas instalacji. Wymagania systemu plików, miejsce na wynik/backup/pliki tymczasowe oraz istotne ograniczenia podaj odbiorcy.

## 3. Utrzymuj jeden generator i czytelny układ

Zachowaj dobry istniejący generator i układ katalogów. W nowym projekcie prosty wzorzec to `package/build.py`, źródła i szablony w `package/installer/`, wydania w `package/dist/`. Nie przenoś działających `tools/build_release.py` / `tools/installer/` tylko dla zgodności z przykładem. Wersję i dane gry utrzymuj w jednym źródle, także w statusie RC i treści CZYTAJ_MNIE (bez pozostawionego numeru starego RC). Nie kopiuj całego generatora dla każdego wydania.

```text
package/dist/<TytulGry>_PL_<wersja>/
├── CZYTAJ_MNIE.txt
├── GameFiles/                    # tylko payload, ze strukturą ścieżek zasobów
├── instaluj.bat
├── instaluj.ps1
├── odinstaluj.bat
├── odinstaluj.ps1
├── instaluj.sh
├── odinstaluj.sh
├── <slug>-patch-linux-x86_64      # tylko gdy potrzebny
└── InstallerSource/              # tylko gdy dołączasz helper: źródła, budowa, licencje
package/dist/<TytulGry>_PL_<wersja>.zip
```

Używaj nazw `instaluj.sh` i `odinstaluj.sh` małymi literami, konsekwentnie w kodzie i instrukcji. Nie dodawaj domyślnie osobnych `OGRANICZENIA.txt`, `SPRAWDZENIA.txt` ani modułu wykrywania Steam obok wejść. Szczegóły techniczne/testowe zostają w projekcie; istotne ostrzeżenia dla odbiorcy nadal należą do `CZYTAJ_MNIE.txt`. Źródła mogą być modularne, nawet jeśli generator scala wydany PowerShell.

Generator powinien:

1. Odmówić nadpisania istniejącego folderu lub ZIP. Nie usuwać starych wydań; przebudowę tej samej wersji wykonywać tylko na wyraźne polecenie, zachowując potrzebną kopię do cofania.
2. Sprawdzić komplet wejść względem wyników integracji, nie tylko liczbę plików. Przy kopiowaniu porównać każdy plik payloadu z integracją; przy deltach odtworzyć każdą z oryginału i porównać wynik. Błędy zgłaszać jawnie, nie wyłącznie przez wyłączalne `assert`.
3. Budować w nowym katalogu roboczym, bez zapisów do gry. Użyć jawnej listy plików wydania; nie pakować przypadkowych zawartości `work/`, `.venv/` czy wcześniejszego ZIP.
4. Jeśli używa Go: zapisać wersję lokalnego toolchaina, kompilować bez automatycznego pobierania modułów/toolchaina, np. `CGO_ENABLED=0`, `GOOS=linux`, `GOARCH=amd64`, `GOAMD64=v1`, `GOTOOLCHAIN=local`, `-trimpath`. Zweryfikować architekturę ELF i brak dynamicznego loadera; dołączyć właściwe licencje i instrukcję budowy. Nie przenosić numeru syscall na inną architekturę.
5. Ustawić SH na LF i prawa wykonywania skryptów/helpera. BAT na CRLF; PS1 z polskimi znakami kodować UTF-8 z BOM dla Windows PowerShell 5.1. Wrapper SH obsługuje utracony bit wykonywalny helpera.
6. Spakować uporządkowaną listę plików z jednym folderem głównym i sprawdzić odczyt ZIP oraz zgodność zawartości z folderem wydania. Powtarzalna procedura nie oznacza identycznego SHA ZIP, jeśli nie ustalono też czasów/metadanych archiwum.

## 4. Zaimplementuj instalację według kontraktu

Stosuj `references/installer-contract.md` na **obu platformach**, w tym kontrolę kompletu payloadu, wyników, backupów i błędów. Nie kopiuj nieprzetestowanego PowerShella z zapewnieniem, że działa. Bez hashy EXE i dodatkowego manifestu dystrybucyjnego: do kontroli delt używaj rozmiarów/SHA256 zasobów oraz listy oczekiwanych ścieżek wbudowanej w instalator. Robocza lista integracji w projekcie jest dozwolona.

Wykrywanie Steam, ręczna ścieżka, postęp, ponowienie i odinstalowanie mają ten sam kontrakt użytkowy na Windows i Linux, choć implementacje mogą być różne.

## 5. Sprawdź dokładnie to, co wydajesz

Po uzyskaniu wymaganej zgody uruchamiaj próby **z rozpakowanego końcowego ZIP**, na odrębnym tymczasowym drzewie w projekcie, nigdy domyślnie na właściwej grze. Nie buduj frameworka QA; wystarczy mały powtarzalny skrypt i log.

- Składnia SH, parsowanie PS1/kompilacja helpera w dostępnych środowiskach; pomoc i propagacja niezerowych kodów błędów przez wrappery.
- Jeden cykl instalacja → ponowienie → odinstalowanie w ścieżce ze spacjami i polskimi znakami. Porównaj **wszystkie** wyniki, pierwsze backupy i odtworzone oryginały. Ponowienie nie zmienia poprawnych zasobów ani backupów; przy optymalizacji braku zapisu sprawdź również mtime/inode, gdzie dostępne.
- Dla wariantu bez zależności ogranicz PATH tak, aby nie było Python/Go, i — jeśli dołączasz helper — sprawdź utratę jego bitu wykonywalnego. Pozostaw zadeklarowane narzędzia systemowe.
- Gdy jest wykrywanie Steam: kontrolowane HOME/rejestr, biblioteka dodatkowa, metadane Flatpak, inny `installdir`; jedna gra bez pytania, wiele z wyborem, brak z ręczną ścieżką. Zamknięte stdin nie może udzielać zgody na niezgodność.
- Krótkie próby odmowy przed zapisem: brak/uszkodzony patch, obcy plik w payloadzie, zły wynik, nieznana zmiana zasobu, nieprawidłowa ścieżka/dowiązanie. Porównaj drzewo przed/po, aby potwierdzić brak zmian.
- Jeśli wdrażasz sprzątanie tmp: sprawdź znane zwykłe pozostałości, symlink, tmp będące hardlinkiem backupu i zachowanie pierwszego backupu. Nie nazywaj tej symulacji testem awarii zasilania.

Niedostępne środowisko oznacz jako **niewykonane**. Test Linux nie potwierdza Windows; symulacja bibliotek nie potwierdza rzeczywistego Steam Deck/Flatpak; lokalny dysk nie jest pomiarem karty SD. Odczyt ZIP i instalacja nie potwierdzają działania spolszczenia w grze.

## 6. Instrukcja i zakończenie

Użyj krótkiego `templates/CZYTAJ_MNIE.txt`, wzorowanego na Beacon Pines RC5: tytuł i wersja → krótki opis → zakres/status → instalacja Windows → Linux/Steam Deck → odinstalowanie. Nie nadpisuj własnej instrukcji użytkownika; uzupełnij fakty, usuń znaczniki i niedotyczące warianty. Flow odbiorcy: rozpakuj całość → uruchom instalator → wykrycie Steam lub wskazanie katalogu → wybierz właściwy język w grze. Bez poradnika technicznego i dziennika QA; istotne wymagania, ograniczenia testów, prawa/licencje i zasady aktualizacji nadal podaj zwięźle. Nie deklaruj pełnego przekładu tylko na podstawie zapełnienia tabeli.

W `docs/PAKOWANIE.md` zapisz zwięźle komendę budowy, źródło payloadu, wersję narzędzi, ścieżkę/rozmiar ZIP, wyniki i niewykonane próby, ograniczenia oraz stan właściwej instalacji i jej paczkę do cofania. Bez dziennika każdej przebudowy. Do repozytorium nadają się narzędzia i instrukcje, nie generowane duże archiwa, binarki, oryginały ani backupy; commit tylko na polecenie.

### Punkt kontrolny wydania

Po rzeczywistym utworzeniu **pierwszej paczki RC oraz pierwszej pełnej paczki** utwórz lub uaktualnij `docs/POSTEP.md`. To dwa osobne punkty, gdy projekt przechodzi RC → pełne wydanie; nie twórz fikcyjnego RC. Zapisz datę, wersję/typ, ścieżkę, zakres, faktyczne testy/wyniki, ograniczenia i następny krok. Zachowaj stan akceptacji próbki/fontu i nierozstrzygnięte kwestie.

Nie zapisuj nieudanej budowy jako gotowego wydania. Przy wznowieniu sprawdź istniejący punkt; nie raportuj osobno każdej przebudowy/następnej RC. Zapis nie wymaga zatrzymania pracy ani pytania o kontynuację. Nadal zostaw krótki punkt wznowienia przed przerwą lub zmianą kontekstu.
