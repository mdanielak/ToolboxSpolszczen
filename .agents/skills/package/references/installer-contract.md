# Wspólny kontrakt instalatora

Domyślnie używaj `../templates/copy-installer/` — nie implementuj od nowa.
Ten sam kontrakt obowiązuje wyjątkowe instalatory delta (`deltas.md`).
Instalator ma **po prostu działać** z grą ze Steam, GOG i Epic.

1. **Log** od startu w folderze instalatora (awaryjnie temp). Zapisuje pytania,
   odpowiedzi, wynik i działania na każdym pliku. Pasek w terminalu podaje `i/N`.
2. **Znajdź grę**: argument → folder instalatora → Steam/GOG/Epic (Linux: Steam,
   Flatpak, Heroic). Rozpoznanie po charakterystycznych `markers`; folder z którymkolwiek
   z opcjonalnych `exclude_markers` (np. demo) jest odrzucany. Jedna gra →
   automatycznie; kilka → wybór numeru; brak → pytanie o ścieżkę w konsoli.
3. **Wersja gry**: maks. 3 kluczowe pliki porównane SHA-256 z oryginałem. Inna
   wersja → pytanie `[t/N]` (Enter = anuluj). Po instalacji na innej wersji —
   pomarańczowy komunikat „zainstalowano, ale może nie działać”. Bez twardej odmowy.
   Nie licz sum całego payloadu ani wyników.
4. **Instalacja**: postęp `i/N`, w logu i przy przekierowaniu `[i/N] Instaluję: plik`.
   Przed pierwszym nadpisaniem
   kopia oryginału w `<gra>/.<slug>-pl/base/`, pliki nowe zapisane w `added.txt`.
   SHA-256 skopiowanych plików, które podmieniają oryginał, trafia do `installed.tsv`.
   Kopię w `base/` odświeża się tylko wtedy, gdy plik w grze nie ma żadnej z tych sum
   (gra go zaktualizowała). Pliki z `keep_existing` (ustawienia gracza) nie są nadpisywane. Pliki podmienia się przez kopię `*.pl-tmp` i zmianę nazwy.
5. **Wynik**: zielony sukces / pomarańczowe ostrzeżenie / czerwony błąd z
   podpowiedzią i ścieżką logu. Kod wyjścia 0/1 (2 = anulowano). Okno nie znika
   przed naciśnięciem Enter w trybie interaktywnym. Brak stanu do odinstalowania
   ma własny komunikat i kod 0.
6. **Odinstalowanie**: przywróć kopie, usuń dodane pliki, usuń folder stanu.
   Plik podmieniony przez grę po instalacji (suma spoza `installed.tsv`) zostaje w grze,
   z zaleceniem sprawdzenia spójności plików. Bez odmowy z powodu zmian po instalacji. Instalacja zostawia w folderze gry
   `odinstaluj-spolszczenie-<slug>.bat`/`.sh` i kopię skryptu w `.<slug>-pl/`, więc odinstalowanie
   działa bez paczki (log wtedy w katalogu tymczasowym).

Nie dodawaj blokad, migawek operacji, rollbacku ani parserów formatów sklepów.
Nie pytaj o zamknięcie gry ani o zgodę na nadpisanie — tylko o rzeczy z pkt 2–3.
