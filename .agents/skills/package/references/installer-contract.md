# Wspólny kontrakt instalatora

Domyślnie używaj `../templates/copy-installer/`, nie implementuj od nowa.
Szczegóły delt czytaj dopiero po wyborze tego formatu: `deltas.md`.

## Bez zbędnych interakcji

- Jawna ścieżka ma pierwszeństwo; błędna nie uruchamia wyszukiwania innej gry.
  Potem folder paczki ze znacznikami, potem Steam (także dodatkowe biblioteki
  i Linux Flatpak). Jedna gra → automatyczny wybór. Zero/wiele → błąd z instrukcją
  `--game` / `-GamePath`. Bez skanowania całych dysków ani zgadywania.
- Czytaj VDF/ACF jako dane, nigdy kod; sprawdzaj AppID, installdir, znaczniki
  katalogu i bezpieczne ścieżki. Hash EXE nie jest znacznikiem zgodności zasobów.
- Bez pytania „czy gra jest zamknięta”. Wykryty proces → odmowa, bez zabijania.
  Brak wiarygodnego wykrywania → informacja o ograniczeniu, nie dodatkowe pytanie.
- **Kopiowanie nadpisuje niezależnie od wersji i hashy zastanych plików**, ale
  dopiero po zachowaniu zastanego stanu. Nie oznacza kompatybilności z każdym
  buildem gry. Delty wymagają poprawnego odtworzenia całego wyniku przed zapisem.

## Zanim podmienisz plik gry

1. Sprawdź kompletny payload względem jawnej listy ścieżek i hashy wbudowanej
   w instalator. Brakujące/dodatkowe/uszkodzone pliki → błąd. SHA nie jest podpisem.
2. Odrzuć wyjście przez `..`, ścieżki absolutne, kolizje plik/katalog i wielkości
   liter, symlinki/reparse points pod zasobami i stanem. Nie obcinaj inode celu:
   podmieniaj gotowym plikiem, aby nie zmienić cudzych hardlinków.
3. Zablokuj równoległe operacje własnego instalatora. Nie obiecuj blokowania gry
   i starych narzędzi, które nie respektują blokady.
4. Sprawdź istniejące pierwsze backupy. Kopia to odrębne dane, nie hardlink do gry;
   nigdy jej nie nadpisuj. Nazwij ją **pierwszym zastanym stanem**, jeśli nie masz
   dowodu czystego oryginału. Brak pliku przed instalacją zapisz jawnie.
5. Przygotuj wszystkie wyniki i kopie sprzed bieżącej operacji. Obsłuż brak miejsca
   przed podmianami; zachowaj tryby plików. Tuż przed podmianą ponownie sprawdź cel.
6. Po podmianach sprawdź wszystkie hashe; dopiero wtedy zapisz stan zakończenia.
   Błąd → próba cofnięcia z kopii sprzed operacji, nie sukces częściowy. Nieudane
   cofnięcie → zachowane kopie, blokada i instrukcja diagnostyki.

## Nadpisanie i odinstalowanie

Numery wersji nie blokują instalacji ani nie powodują pytań. Zgodnego pliku nie
trzeba przepisywać. Zmieniona lista zasobów wymaga historii wszystkich objętych
plików; nie usuwaj samoczynnie plików pominiętych w nowej wersji. Zachowaj źródła
instalatora i poprzednie paczki, zwłaszcza jeśli zmieniasz format stanu.

Odinstalowanie nie wymaga payloadu. Przed przywróceniem sprawdza komplet kopii
oraz bieżące pliki względem stanu zainstalowanego. Późniejsza obca zmiana → błąd,
nie usunięcie cudzych danych. Przywróć pierwszy zastany stan, a pliki wcześniej
nieistniejące usuń tylko gdy są nadal własnym zgodnym wynikiem. Zapisów gry nie
ruszaj. Nie czyść backupów ani pozostałości globem. Przerwana operacja wymaga
oceny snapshotów; nie usuwaj blokady automatycznie po restarcie.

## Komunikaty i dowody

Log od początku (folder paczki, awaryjnie temp); widoczne etapy, licznik i nazwy
plików. Dla każdego zmienianego pliku wypisz `Instaluję: resources.pak...`, a po
kontroli wyniku `Zainstalowano: resources.pak`; identyczny plik → `Bez zmian`.
Odinstalowanie analogicznie: przywracanie albo usunięcie dodanego pliku. Te same
komunikaty w logu. Przy długich operacjach nie wymyślaj procentu ani ETA. Końcowy banner:
`Instalacja zakończona sukcesem :)` albo `Operacja nie powiodła się`, etap,
ścieżka logu i niezerowy kod błędu. Kolory zielony/czerwony, tekst czytelny bez nich.
Wrappery zachowują kod. Odinstalowanie ma analogiczny wynik.

Atomowa podmiana pliku nie jest transakcją całego wydania. Test cofnięcia błędu
nie potwierdza odporności na kill/utratę zasilania ani dowolne obce równoległe
zapisy. Test Linux nie potwierdza Windows czy działania spolszczenia w grze.
