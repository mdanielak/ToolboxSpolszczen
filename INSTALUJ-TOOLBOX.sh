#!/bin/sh
set -eu

usage() {
 printf '%s\n' 'Użycie: sh INSTALUJ-TOOLBOX.sh --projekt "path/to/dir"' \
  'Kopiuje toolbox do .opencode w istniejącym katalogu projektu.' \
  'Istniejące pliki i katalogi skilli są pomijane w całości.'
}

fail() {
 printf 'Błąd: %s\n' "$*" >&2
 exit 1
}

if [ "$#" -eq 1 ] && { [ "$1" = '--help' ] || [ "$1" = '-h' ]; }; then
 usage
 exit 0
fi
if [ "$#" -ne 2 ]; then
 usage >&2
 fail 'Wymagany jest dokładnie jeden argument --projekt ze ścieżką.'
fi
[ "$1" = '--projekt' ] || fail "Nieznany argument: $1. Użyj --projekt lub --help."
[ -n "$2" ] || fail 'Ścieżka projektu nie może być pusta.'

# Ścieżki względne liczymy od katalogu wywołania, nie od katalogu skryptu.
case $2 in
 /*) project=$2 ;;
 *) project=./$2 ;;
esac
[ -d "$project" ] || fail "Katalog projektu nie istnieje: $2"
project=$(CDPATH= cd -- "$project" && pwd -P)
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
dst=$project/.opencode

# Sprawdź wszystkie katalogi przed pierwszym zapisem. Nie wychodź przez
# dowiązanie .opencode lub sekcji do innego projektu / konfiguracji globalnej.
for dir in "$dst" "$dst/agents" "$dst/commands" "$dst/skills"; do
 [ ! -L "$dir" ] || fail "Katalog docelowy jest dowiązaniem: $dir"
 if [ -e "$dir" ] && [ ! -d "$dir" ]; then
  fail "Ścieżka docelowa nie jest katalogiem: $dir"
 fi
done
for section in agents commands skills; do
 [ -d "$src/.opencode/$section" ] || fail "Brak sekcji w paczce: $section"
done

copied=0
skipped=0
for section in agents commands skills; do
 mkdir -p "$dst/$section"
 for item in "$src/.opencode/$section/"*; do
  [ -e "$item" ] || [ -L "$item" ] || continue
  target="$dst/$section/$(basename "$item")"
  if [ -e "$target" ] || [ -L "$target" ]; then
   printf 'Pomijam istniejący: %s\n' "$target"
   skipped=$((skipped + 1))
  else
   cp -R "$item" "$target"
   copied=$((copied + 1))
  fi
 done
done
printf 'Gotowe. Toolbox projektu: %s\n' "$dst"
printf 'Skopiowano elementów: %s; pominięto: %s.\n' "$copied" "$skipped"
printf 'Uruchom opencode w katalogu: %s\n' "$project"
printf '%s\n' 'Następnie wpisz /spolszcz. Konfiguracja globalna nie została zmieniona.'
