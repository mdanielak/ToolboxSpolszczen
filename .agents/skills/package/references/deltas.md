# Instalator delta — tylko wyjątkowo

Domyślny dla silników innych niż Unity jest **instalator kopiujący**
(`../templates/copy-installer/`). Deltę wybierz tylko wtedy, gdy pełne pliki są
nieracjonalnie duże (np. setki MB do zmiany kilku tekstów), i zapisz powód w
`docs/PAKOWANIE.md`. To zadanie programistyczne AGENTA: sam napisz generator patchy
oraz instalator dla formatu tej gry. Historyczne przykłady z innych projektów znajdziesz w `../../game-recon/references/engines/cases/` — nie kopiuj z nich zbędnych pytań ani złożoności.

## Zachowanie dla gracza

Dokładnie jak `installer-contract.md` (log, szukanie gry, pytanie o ścieżkę,
postęp, kolorowy wynik, kopia oryginałów, odinstalowanie). Różnice:

- Delta działa tylko na pliku, z którego ją policzono, więc **zawsze** sprawdź
  SHA-256 pliku źródłowego każdej delty (to jest kontrola wersji; jeśli plików
  jest dużo, sprawdzaj maks. 3 kluczowe, a resztę oceniaj po wyniku narzędzia).
- Inna wersja → `[T/n]` jak w kontrakcie. Po „T” spróbuj zastosować deltę na kopii:
  udało się → podmień plik i pokaż pomarańczowe ostrzeżenie; nie udało się →
  czerwony błąd, oryginał zostaje nietknięty.
- Brak blokad, migawek operacji i rollbacku. Kopia oryginału przed pierwszą
  podmianą wystarcza do odinstalowania.

## Narzędzia gracza

Gracz nie instaluje Pythona/Go i nie pobiera zależności. Jeśli potrzebny helper,
dołącz samodzielny program dla właściwej platformy/architektury wraz ze źródłami
i licencją. Dla Go: `CGO_ENABLED=0`, właściwe `GOOS`/`GOARCH` (amd64: `GOAMD64=v1`),
`GOTOOLCHAIN=local`, `-trimpath`. SH: LF i bit wykonywania; BAT: CRLF i zachowany
kod wyjścia; PS1: UTF-8 z BOM dla PowerShell 5.1.

## Budowa i testy

Buduj delty z czystych oryginałów, sprawdź każdą przez odtworzenie i porównanie
z plikiem zintegrowanym. Wydanie: osobny wersjonowany folder i ZIP, bez nadpisywania
poprzednich. Testuj z końcowego ZIP na kopii gry: instalacja, ponowna instalacja,
inna wersja (`n` i `T`), odinstalowanie bez payloadu. Test na kopii nie potwierdza
działania w grze.
