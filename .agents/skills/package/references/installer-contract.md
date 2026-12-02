# Wspólny kontrakt instalatora

Domyślnie używaj `../templates/copy-installer/` — nie implementuj od nowa.
Ten sam kontrakt obowiązuje wyjątkowe instalatory delta (`deltas.md`).
Instalator ma **po prostu działać** z grą ze Steam, GOG i Epic.

1. **Log** od startu w folderze instalatora (awaryjnie temp); wszystko, co widzi
   gracz, trafia też do logu.
2. **Znajdź grę**: argument → folder instalatora → Steam/GOG/Epic (Linux: Steam,
   Flatpak, Heroic). Rozpoznanie po charakterystycznych `markers`. Jedna gra →
   automatycznie; kilka → wybór numeru; brak → pytanie o ścieżkę w konsoli.
3. **Wersja gry**: maks. 3 kluczowe pliki porównane SHA-256 z oryginałem. Inna
   wersja → pytanie `[T/n]` (Enter = tak). Po instalacji na innej wersji —
   pomarańczowy komunikat „zainstalowano, ale może nie działać”. Bez twardej odmowy.
   Nie licz sum całego payloadu ani wyników.
4. **Instalacja**: postęp `[i/N] Instaluję: plik`; przed pierwszym nadpisaniem
   kopia oryginału w `<gra>/.<slug>-pl/base/`, pliki nowe zapisane w `added.txt`.
   SHA-256 skopiowanych plików, które podmieniają oryginał, trafia do `installed.tsv`.
   Kopię w `base/` odświeża się tylko wtedy, gdy plik w grze nie ma żadnej z tych sum
   (gra go zaktualizowała). Pliki podmienia się przez kopię `*.pl-tmp` i zmianę nazwy.
5. **Wynik**: zielony sukces / pomarańczowe ostrzeżenie / czerwony błąd z
   podpowiedzią i ścieżką logu. Kod wyjścia 0/1 (2 = anulowano). Okno nie znika
   przed przeczytaniem wyniku.
6. **Odinstalowanie**: przywróć kopie, usuń dodane pliki, usuń folder stanu.
   Bez sum i bez odmowy z powodu zmian po instalacji.

Nie dodawaj blokad, migawek operacji, rollbacku ani parserów formatów sklepów.
Nie pytaj o zamknięcie gry ani o zgodę na nadpisanie — tylko o rzeczy z pkt 2–3.
