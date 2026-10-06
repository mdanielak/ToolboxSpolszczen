# Kontrakt instalatora spolszczenia

Wymagania do implementacji i przeglądu, nie deklaracja, że każdy istniejący instalator już je spełnia. Stosuj na Windows i Linux. Mechanizm kopiowania plików może być prostszy niż silnik delt, ale nadal musi chronić cudze dane.

## Katalog gry i Steam

Kolejność wyboru:

1. Jawny argument katalogu gry (najwyższy priorytet; błędny argument powoduje błąd, nie ciche wyszukanie innej gry).
2. Katalog paczki, jeśli zawiera rozpoznane znaczniki gry.
3. Zarejestrowane biblioteki Steam: jedna gra → automatyczny wybór z wypisaniem ścieżki; wiele → wybór numeru lub ścieżki; zero → pytanie o ścieżkę non-Steam.

Nie skanuj całych dysków. Windows: znane wpisy Steam w HKCU/HKLM i standardowe katalogi. Linux: standardowe katalogi Steam, absolutny `XDG_DATA_HOME`, Steam Flatpak. Czytaj `steamapps/libraryfolders.vdf` (w razie potrzeby także starsze `config/libraryfolders.vdf`) oraz `appmanifest_<AppID>.acf`. Nazwę gry bierz z potwierdzonego `installdir`, nie wyłącznie z tytułu marketingowego. Metadane parsuj jako dane, nigdy jako kod; obsłuż escapowanie VDF. Odrzuć `installdir` z separatorami, ścieżką absolutną, `.` lub `..`. Deduplikuj kanoniczne ścieżki bibliotek/gier.

Sprawdź znaczniki gry (np. obecność EXE i katalogu danych), nie hash EXE. Ręczne non-Steam nadal wymaga kontroli zasobów. Zła odpowiedź, anulowanie albo EOF w miejscu wymagającym odpowiedzi kończą operację bez zapisu. Tryb `--find-game`, jeśli obecny, wyłącznie czyta i wypisuje kandydatów.

## Zgodność wersji

Build Steam odczytuj tylko z manifestu właściwego AppID i wskazującego wybrany katalog. To pomoc diagnostyczna, nie dowód zgodności wszystkich zasobów.

Domyślnie niezgodne źródło blokuje patchowanie. Opcjonalny tryb znany z Bloomtown można dodać, gdy silnik potrafi **przed zapisem** odtworzyć i sprawdzić wszystkie wyniki z rzeczywistego źródła:

- Inny/nieznany build albo SHA/rozmiar źródła → jawne ostrzeżenie i jednorazowa zgoda na próbę w ramach operacji, np. `Zainstalować mimo to [T/n]`.
- Jeśli stosujesz tę dokładną konwencję, Enter/T oznacza zgodę, n odmowę; **EOF nie oznacza Enter ani zgody**. Cofanie ma osobny komunikat o przywróceniu.
- Zgoda nigdy nie omija granic COPY, formatu patcha, kontroli rozmiaru/SHA256 każdego wyniku, ochrony backupów ani odmowy nadpisania nieznanych modyfikacji.
- Backup przechowuje rzeczywiste źródło, także gdy różni się od referencyjnego. Poprawny wynik patcha nie gwarantuje kompatybilności niepatchowanych plików innego buildu.

Nie dodawaj opcji „force” zapisującej wynik z błędnym SHA.

## Preflight całej paczki

Zanim zmienisz jakikolwiek plik gry lub usuniesz pozostałość tmp:

- Porównaj komplet ścieżek payloadu z niezależną listą oczekiwaną wbudowaną przy budowie w **oba** instalatory. Samo znalezienie wszystkich istniejących `*.delta.gz` nie wykrywa brakującego patcha. Odrzuć brakujące, dodatkowe i kolidujące ścieżki (także kolizje wielkości liter dla Windows).
- Odrzuć ścieżki absolutne, wyjście przez `..`, niedozwolone typy plików, przekierowane katalogi zasobów i symlinki; Windows także reparse points/junction. Ścieżki wynikowe, backupy i tmp muszą pozostać pod wybranym katalogiem. Linki typowe dla katalogów głównych Steam można najpierw rozwiązać, ale nie wolno dowolnie podążać za linkami wewnątrz patchowanego drzewa.
- Sprawdź format/wersję, dekompresję, granice i limity pamięci/rozmiaru. W delcie weryfikuj źródło i każdy odtworzony wynik. Nie uznawaj checksum za podpis/autentyczność paczki.
- Sprawdź istniejące pierwsze backupy i bieżące zasoby. Rozpoznaj: oryginał, oczekiwany wynik tej wersji, stan obcy. Obcy stan zatrzymuje operację; nie traktuj go jako nowego oryginału. Poprawny wynik bez wymaganego backupu nie uprawnia do utworzenia „oryginalnego” backupu z już spolszczonego pliku.
- Sprawdź uprawnienia i zapotrzebowanie na miejsce; jeśli nie da się wiarygodnie sprawdzić wolnego miejsca, ujawnij to i obsłuż błąd zapisu bez podmiany niekompletnego wyniku.

Dla plików dodawanych przez moda zapisz stan „wcześniej nie istniał”; odinstalowanie usuwa tylko taki własny, nadal zgodny plik. Nie usuwaj katalogów z cudzą zawartością.

## Backup i podmiana

1. Wymagaj zamknięcia gry. Jeśli nie wykrywasz procesu, napisz to zamiast deklarować automatyczną ochronę. Wprowadź blokadę równoległych operacji własnego instalatora; nie twierdź, że blokuje grę lub stare instalatory, które jej nie respektują.
2. Po preflight przygotuj komplet wyników i potrzebne nowe backupy w osobnych plikach tymczasowych na właściwych systemach plików. Twórz je bez nadpisywania obcych wpisów.
3. Pierwszy backup zawiera odrębną kopię danych, nie hardlink do zasobu gry. Publikuj go dopiero po pełnym zapisie i wymaganym utrwaleniu, operacją niepozwalającą zastąpić istniejącego backupu. Można użyć hardlinka **z ukończonej kopii tymczasowej backupu**, nie z oryginału. Jeśli wymagane są hardlinki, jasno wymagaj obsługującego je systemu plików; nie przechodź po cichu na nadpisujący fallback.
4. Przed podmianami ponownie sprawdź, czy źródła/backupy nie zmieniły się od kontroli. Zachowaj wymagane tryby plików. Podmieniaj gotowym plikiem zamiast obcinać istniejący inode, również ze względu na hardlinki.
5. Nie przepisuj wyniku już zgodnego, gdy istnieje poprawny pierwszy backup. Nigdy nie nadpisuj pierwszego backupu przy ponowieniu.
6. Zakończ niezerowym kodem przy błędzie; podaj etap i plik. Wrapper BAT/SH musi zachować kod właściwego instalatora. Nie wypisuj „gra niezmieniona”, jeżeli błąd wystąpił już po podmianie części plików.

Preflight i atomowa podmiana pojedynczego pliku **nie są transakcją całej paczki**, automatycznym rollbackiem ani gwarancją odporności na utratę zasilania. Nie obiecuj ich bez osobnej implementacji i prób.

## Odinstalowanie, aktualizacja i pozostałe tmp

- Odinstalowanie sprawdza całość przed przywracaniem, odmawia przy brakującym/uszkodzonym backupie lub obcej zmianie bieżącego pliku; zachowuje pierwszy backup. Nie dotyka zapisów gry.
- Przed nową wersją zachowaj kompletną paczkę i opis stanu aktualnej instalacji do cofania. Jeśli instalator nie obsługuje sprawdzonej migracji, użyj **instalatora zainstalowanej wersji** do jej cofnięcia przed nową instalacją. Rób to tylko po uzyskaniu wymaganej zgody. Nowsza paczka nie musi umieć odinstalować starszej, chyba że zgodność została potwierdzona.
- Po przerwaniu nie kasuj `*.tmp` ani `*.bak` globem. Automatyczne sprzątanie obejmuje wyłącznie dokładnie znane nazwy zwykłych plików tmp, po poprawnym preflight całej paczki i sprawdzeniu tożsamości/rozmiaru/mtime ponownie tuż przed usunięciem. Symlink lub zmiana w trakcie → odmowa.
- Usuwaj wpis tmp (unlink), nie obcinaj zawartości: tmp może być hardlinkiem pierwszego backupu. Nie usuwaj samego backupu. Następnie utwórz nowe tmp w trybie wyłącznego tworzenia. Te kontrole nie oznaczają odporności na dowolnego równoległego autora zmian.
- Sprzątanie tmp nie naprawia uszkodzonych/brakujących źródeł/backupów i nie gwarantuje wznowienia dowolnej starej wersji. Ponowienie tej samej paczki zalecaj tylko dla stanów obsługiwanych i sprawdzonych; przy nieznanym stanie zatrzymaj się z instrukcją diagnostyki.

## Postęp i wolne nośniki

Pokazuj osobno sprawdzanie, przygotowanie plików, backupy, podmiany i końcowe utrwalanie: licznik plików, nazwę i czas. Przy długiej operacji dodaj heartbeat, np. co 5 s, bez fikcyjnego procentu/ETA i bez zagłuszania pytania interaktywnego.

Ogranicz powtórne odczyty/hashes i zbędne zapisy przy ponowieniu. Nie usuwaj barier utrwalania tylko po to, by skrócić czas. Opcjonalna optymalizacja Bloomtown Linux: grupowanie `syncfs` dla każdego użytego systemu plików po przygotowaniu danych, publikacji backupów i podmianach, z obsługą błędów. `syncfs` może czekać na zapisy innych programów; nie gwarantuje czasu ani pełnej transakcji. Nie przenoś tego mechanicznie do Windows lub innych ABI. Deklarację przyspieszenia SD opieraj na pomiarze SD, nie lokalnego SSD.
