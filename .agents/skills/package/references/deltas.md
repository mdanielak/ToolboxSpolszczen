# Instalator delta — domyślny dla silników innych niż Unity

Dla silników innych niż Unity traktuj delta jako pierwszą opcję; jeśli brak stabilnego formatu patchy lub koszt delt jest nieracjonalny, opisz techniczny powód i użyj copy-installer. To zadanie programistyczne AGENTA: zaprojektuj i napisz generator patchy oraz instalator dla formatu plików tej konkretnej gry. Nie zakładaj, że użytkownik musi dostarczyć gotowy program, patche lub helper. Najpierw wspólny `installer-contract.md`. Doświadczenia: `bloomtown.md`,
`beacon-pines.md` oraz notes odpowiedniego silnika. To materiały historyczne,
nie polecenie kopiowania pytań `[T/n]` ze starego instalatora.

## Źródło i wynik

- Buduj z czystych oryginałów lub udowodnionych pierwszych backupów, nigdy
  ze spolszczonego zasobu uznanego za oryginał na podstawie samej nazwy.
- Wbuduj listę wszystkich delt, rozmiary i SHA-256 wyników oraz wymagane źródła.
  Porównaj komplet payloadu; samo znalezienie istniejących `*.delta.gz` nie
  wykrywa brakującej delty. Zweryfikuj format, dekompresję, limity, granice COPY
  i każdy wynik **przed pierwszą podmianą**. Nie używaj wyłączalnego `assert`.
- Nie pytaj o wersję ani zgodę na nadpisanie. Użyj zgodnego źródła lub backupu;
  numer wersji sam nie blokuje instalacji. Jeśli silnik umie odtworzyć cały
  prawidłowy wynik z nieznanego źródła, zachowaj rzeczywisty stan sprzed operacji.
  Jeśli nie umie — odmów z konkretnym błędem zamiast uszkadzać grę.
- Nie dodawaj `force` pomijającego hash wyniku. Build Steam odczytany z manifestu
  właściwego AppID to informacja diagnostyczna, nie dowód zgodności zasobów.
  Poprawna delta nie dowodzi zgodności niepatchowanych plików innego buildu.

## Generator i helper

Zachowaj istniejący generator, jeden zestaw źródeł i osobne wersjonowane wydania.
Odmów nadpisania folderu/ZIP, nie usuwaj historii. Buduj na kopiach, sprawdź każdą
deltę przez odtworzenie i porównanie z integracją. ZIP: jawna lista wejść,
jeden folder, odczyt archiwum i zgodność bajtowa z folderem wydania.

Gracz nie instaluje Pythona/Go i nie pobiera zależności. Jeśli potrzebny helper
Linux, dołącz samodzielny program dla właściwej architektury, źródła, instrukcję
budowy i licencje. Dla Go używaj lokalnego toolchaina bez pobierania:
`CGO_ENABLED=0`, `GOOS=linux`, właściwe `GOARCH`, dla amd64 `GOAMD64=v1`,
`GOTOOLCHAIN=local`, `-trimpath`. Zapisz wersję i sprawdź ELF/brak dynamicznego
loadera. Nie przenoś numerów syscall między architekturami.

SH: LF i bit wykonywania; wrapper może przywrócić bit helpera. BAT: CRLF,
kod wyjścia zachowany. PS1: UTF-8 BOM dla PowerShell 5.1. Bez obietnicy Windows
na podstawie samego przeczytania PowerShella.

## Backup, awarie i wydajność

Pierwsze kopie publikuj dopiero po pełnym zapisie i sprawdzeniu, bez możliwości
nadpisania istniejącej. Nie twórz hardlinka do zasobu gry. Dopuszczalny hardlink
z ukończonej odrębnej kopii wymaga jawnego wsparcia FS, bez nadpisującego fallbacku.
Przed podmianą ponownie sprawdź źródła i backupy, zachowaj prawa plików.

Nie sprzątaj `*.tmp`/`*.bak` globem. Sprzątanie dotyczy tylko własnych dokładnych
nazw po preflight i sprawdzeniu typu/tożsamości; unlink, nigdy obcięcie inode.
Przerwanie/zmiana/symlink → diagnostyka. Brak dowodu bezpiecznego wznowienia nie
uprawnia do kasowania blokady. Zachowaj paczkę starego instalatora, jeśli zmieniasz
format stanu — nie deklaruj automatycznej migracji bez prób.

Pokazuj przygotowanie, backupy, podmiany i utrwalanie osobno. Dla długich operacji
można dodać heartbeat, bez wymyślonych procentów/ETA. Nie usuwaj kontroli i barier
utrwalania tylko dla szybkości. Grupowanie `syncfs` dotyczy właściwych FS/ABI;
nie gwarantuje transakcji ani czasu. Wydajność karty SD oceniaj na SD, nie SSD.

Testuj z końcowego ZIP: cały cykl i wszystkie wyniki, niezgodne źródło,
niekompletny patch, uszkodzony wynik, brak miejsca, błąd i cofnięcie, backupy,
ponowienie, odinstalowanie bez payloadu, wrappery i brak zależności u gracza.
Symulacja błędu nie jest testem awarii zasilania.
