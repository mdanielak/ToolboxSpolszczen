---
name: package
description: Twórz powtarzalne paczki ZIP spolszczeń z instalacją i odinstalowaniem Windows/Linux/Steam Deck, wykrywaniem Steam i bez Pythona u odbiorcy; wzorzec Bloomtown RC6.
---

# package

Używaj po integracji spolszczenia na kopiach albo przy przebudowie samego instalatora. Wynik: wersjonowany folder i ZIP, źródła generatora/instalatorów oraz krótki zapis faktycznych sprawdzeń. To procedura dla agenta, nie gotowy uniwersalny silnik patchowania.

Przed implementacją przeczytaj `references/installer-contract.md`. Przy przenoszeniu rozwiązań Bloomtown przeczytaj również `references/bloomtown.md`; nie traktuj ograniczeń tego przypadku jako zalecanej implementacji. Ścieżki tych materiałów są względem katalogu skilla.

## 1. Rozpoznaj wejście i zachowaj ustalenia

- Przeczytaj projektowe `ANALIZA.md`, `docs/POSTEP.md`, `docs/PAKOWANIE.md`, istniejący generator, instalatory i instrukcję najnowszego wydania, jeśli istnieją. Nowsza instrukcja poprawiona przez użytkownika ma pierwszeństwo przed starym szablonem; przenieś zaakceptowane zmiany także do źródeł generatora.
- Ustal nazwę/slug gry, wersję RC lub pełną, platformy/architektury, znaczniki katalogu gry, względne ścieżki zasobów, AppID/build Steam (jeśli potwierdzone), slot językowy, zakres, źródło oryginałów, wyniki integracji i aktualnie zainstalowaną wersję. Nie wpisuj identyfikatorów Bloomtown do innej gry.
- Oryginał, kopia integracyjna, najnowszy ZIP i aktualna instalacja to odrębne stany. Delty buduj z czystych oryginałów lub zweryfikowanych pierwszych backupów, nigdy ze spolszczonej gry.
- Przy zmianie wyłącznie instalatora użyj dokładnie sprawdzonego payloadu poprzedniego wydania, porównując go bajtowo. Nie uruchamiaj ponownie tłumaczenia/importu bez potrzeby.
- Respektuj zgody sesji: shell, pobieranie narzędzi, instalacja i wdrożenie wymagają odpowiednich uprawnień. Budowa ZIP nie jest zgodą na instalację w prawdziwej grze, commit ani push. Nie zmieniaj modelu, nie deleguj tłumaczenia.

## 2. Dobierz payload i wymagania odbiorcy

Preferuj najmniejszy wystarczający format: pliki moda/lokalizacji, dozwolone zmienione zasoby albo delty dla dużych archiwów. Nie dołączaj całej gry, EXE, backupów, zapisów, środowiska autora ani oryginalnych fontów bez podstawy licencyjnej. Sam format delta nie rozstrzyga praw do dystrybucji.

Domyślny profil wzorowany na Bloomtown:

- **Windows:** `instaluj.bat` → lokalny `instaluj.ps1`, systemowy Windows PowerShell 5.1+, bez Pythona i pobierania zależności.
- **Linux x86-64 / Steam Deck:** `instaluj.sh` → dołączony statyczny program patchujący, np. Go z biblioteką standardową. Python/Go mogą być potrzebne autorowi, nie odbiorcy. Sam wrapper SH nie zastępuje programu odtwarzającego delty.
- Przy zwykłym kopiowaniu niewielkich plików nie dodawaj helpera Go bez potrzeby. Dla innych architektur przygotuj osobny zweryfikowany wariant albo jawnie odmów uruchomienia.
- Windows uruchamiany przez Proton to nie natywny build Linux. Rozdziel ich payloady; nie kopiuj Windowsowego `winhttp.dll` do natywnego Linux.

Nie pobieraj nic podczas instalacji. Wymagania systemu plików, miejsce na wynik/backup/pliki tymczasowe oraz istotne ograniczenia podaj odbiorcy.

## 3. Utrzymuj jeden generator i czytelny układ

Zachowaj dobry istniejący generator; w nowym projekcie przygotuj `tools/build_release.py` (lub odpowiednik stosowany w projekcie), źródła instalatora i szablony pod `tools/installer/`. Wersję oraz dane gry utrzymuj w jednym źródle i podstawiaj do wszystkich wejść. Nie twórz nowej kopii całego generatora dla każdego RC.

```text
build/<Gra>_spolszczenie_<wersja>/
├── CZYTAJ_MNIE.txt
├── GameFiles/                    # tylko payload, ze strukturą ścieżek zasobów
├── instaluj.bat
├── instaluj.ps1
├── odinstaluj.bat
├── odinstaluj.ps1
├── instaluj.sh
├── odinstaluj.sh
├── <slug>-patch-linux-x86_64      # tylko gdy potrzebny
└── InstallerSource/              # źródła helpera, sposób budowy, wymagane licencje
build/<Gra>_spolszczenie_<wersja>.zip
```

Używaj nazw `instaluj.sh` i `odinstaluj.sh` małymi literami, konsekwentnie w kodzie i instrukcji. Nie dodawaj domyślnie osobnych `OGRANICZENIA.txt`, `SPRAWDZENIA.txt` ani modułu wykrywania Steam obok wejść. Szczegóły techniczne/testowe zostają w projekcie; istotne ostrzeżenia dla odbiorcy nadal należą do `CZYTAJ_MNIE.txt`. Źródła mogą być modularne, nawet jeśli generator scala wydany PowerShell.

Generator powinien:

1. Odmówić nadpisania istniejącego folderu lub ZIP. Nie usuwać starych wydań; przebudowę tej samej wersji wykonywać tylko na wyraźne polecenie, zachowując potrzebną kopię do cofania.
2. Sprawdzić komplet wejść względem wyników integracji, bez opierania się tylko na liczbie znalezionych patchy. Odtworzyć każdą deltę z oryginału i porównać wynik z integracją. Błędy zgłaszać jawnie, nie wyłącznie przez wyłączalne `assert`.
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
- Dla wariantu bez zależności ogranicz PATH tak, aby nie było Python/Go, i sprawdź utratę bitu wykonywalnego helpera. Pozostaw zadeklarowane narzędzia systemowe.
- Gdy jest wykrywanie Steam: kontrolowane HOME/rejestr, biblioteka dodatkowa, metadane Flatpak, inny `installdir`; jedna gra bez pytania, wiele z wyborem, brak z ręczną ścieżką. Zamknięte stdin nie może udzielać zgody na niezgodność.
- Krótkie próby odmowy przed zapisem: brak/uszkodzony patch, obcy plik w payloadzie, zły wynik, nieznana zmiana zasobu, nieprawidłowa ścieżka/dowiązanie. Porównaj drzewo przed/po, aby potwierdzić brak zmian.
- Jeśli wdrażasz sprzątanie tmp: sprawdź znane zwykłe pozostałości, symlink, tmp będące hardlinkiem backupu i zachowanie pierwszego backupu. Nie nazywaj tej symulacji testem awarii zasilania.

Niedostępne środowisko oznacz jako **niewykonane**. Test Linux nie potwierdza Windows; symulacja bibliotek nie potwierdza rzeczywistego Steam Deck/Flatpak; lokalny dysk nie jest pomiarem karty SD. Odczyt ZIP i instalacja nie potwierdzają działania spolszczenia w grze.

## 6. Instrukcja i zakończenie

Użyj `templates/CZYTAJ_MNIE.txt` jako punktu wyjścia, nie nadpisuj nim własnej instrukcji użytkownika. Uzupełnij fakty, usuń znaczniki i niedotyczące warianty. Podaj zakres, instalację/cofnięcie, slot językowy, platformy, wymagania i istotne ograniczenia. Nie deklaruj pełnego przekładu wyłącznie na podstawie zapełnienia głównej tabeli.

W `docs/PAKOWANIE.md` zapisz zwięźle komendę budowy, źródło payloadu, wersję narzędzi, ścieżkę/rozmiar ZIP, wyniki i niewykonane próby, ograniczenia oraz stan właściwej instalacji i jej paczkę do cofania. Bez dziennika każdej przebudowy. Do repozytorium nadają się narzędzia i instrukcje, nie generowane duże archiwa, binarki, oryginały ani backupy; commit tylko na polecenie.

### Punkt kontrolny wydania

Po rzeczywistym utworzeniu **pierwszej paczki RC oraz pierwszej pełnej paczki** utwórz lub uaktualnij `docs/POSTEP.md`. To dwa osobne punkty, gdy projekt przechodzi RC → pełne wydanie; nie twórz fikcyjnego RC. Zapisz datę, wersję/typ, ścieżkę, zakres, faktyczne testy/wyniki, ograniczenia i następny krok. Zachowaj stan akceptacji próbki/fontu i nierozstrzygnięte kwestie.

Nie zapisuj nieudanej budowy jako gotowego wydania. Przy wznowieniu sprawdź istniejący punkt; nie raportuj osobno każdej przebudowy/następnej RC. Zapis nie wymaga zatrzymania pracy ani pytania o kontynuację. Nadal zostaw krótki punkt wznowienia przed przerwą lub zmianą kontekstu.
