#!/bin/sh
set -eu

usage() {
 printf '%s\n' 'Użycie: sh INSTALUJ-TOOLBOX.sh --projekt "path/to/dir" [--aktualizuj]' \
  'Kopiuje toolbox do .opencode w istniejącym katalogu projektu.' \
  'Domyślnie istniejące elementy są pomijane w całości.' \
  '--aktualizuj: zastępuje zmienione pliki z backupem; zachowuje notesy i cases/.'
}
fail() {
 printf 'Błąd: %s\n' "$*" >&2
 exit 1
}

if [ "$#" -eq 1 ] && { [ "$1" = '--help' ] || [ "$1" = '-h' ]; }; then
 usage
 exit 0
fi
update=0
if [ "$#" -eq 3 ] && [ "$3" = '--aktualizuj' ]; then
 update=1
 set -- "$1" "$2"
fi
if [ "$#" -ne 2 ]; then
 usage >&2
 fail 'Podaj --projekt ze ścieżką i opcjonalnie --aktualizuj.'
fi
[ "$1" = '--projekt' ] || fail "Nieznany argument: $1. Użyj --projekt lub --help."
[ -n "$2" ] || fail 'Ścieżka projektu nie może być pusta.'
case $2 in
 /*) project=$2 ;;
 *) project=./$2 ;;
esac
[ -d "$project" ] || fail "Katalog projektu nie istnieje: $2"
project=$(CDPATH= cd -- "$project" && pwd -P)
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
cr=$(printf '\r')
case $src in
 *'
'*|*"$cr"*) fail 'Ścieżka toolboxa nie może zawierać nowej linii.' ;;
esac
dst=$project/.opencode

for dir in "$dst" "$dst/agents" "$dst/commands" "$dst/skills"; do
 [ ! -L "$dir" ] || fail "Katalog docelowy jest dowiązaniem: $dir"
 if [ -e "$dir" ] && [ ! -d "$dir" ]; then
  fail "Ścieżka docelowa nie jest katalogiem: $dir"
 fi
done
[ ! -L "$src/.opencode" ] || fail 'Źródłowe .opencode jest dowiązaniem.'
for section in agents commands skills; do
 [ -d "$src/.opencode/$section" ] || fail "Brak sekcji w paczce: $section"
done

new_pointer=$dst/TOOLBOXSPOLSZCZEN.txt
old_pointer=$dst/PROJEKTSPOLSZCZENAI.txt
replace_pointer=0
conflicts=''
for pointer in "$new_pointer" "$old_pointer"; do
 [ ! -L "$pointer" ] || fail "Wskazanie toolboxa jest dowiązaniem: $pointer"
 if [ -e "$pointer" ]; then
  [ -f "$pointer" ] || fail "Wskazanie toolboxa nie jest plikiem: $pointer"
  previous=''
  IFS= read -r previous < "$pointer" || :
  previous=${previous%"$cr"}
  if [ "$previous" != "$src" ]; then
   [ "$update" -eq 1 ] || fail "Projekt wskazuje inny toolbox ($pointer): $previous. Użyj --aktualizuj, aby zatwierdzić zmianę."
   replace_pointer=1
   conflicts="${conflicts}${pointer}: ${previous}
"
  fi
 fi
done

# Preflight przed pierwszym zapisem: także pliki ukryte i głębokie konflikty typów.
check_tree() {
 [ ! -L "$1" ] || fail "Dowiązanie w drzewie: $1"
 if [ -d "$1" ]; then
  for child in "$1"/* "$1"/.[!.]* "$1"/..?*; do
   [ -e "$child" ] || [ -L "$child" ] || continue
   check_tree "$child"
  done
 elif [ -e "$1" ] && [ ! -f "$1" ]; then
  fail "Nieobsługiwany typ pliku: $1"
 fi
}
check_pairs() {
 if [ -d "$1" ]; then
  [ ! -e "$2" ] || [ -d "$2" ] || fail "Konflikt katalog/plik: $2"
  for child in "$1"/* "$1"/.[!.]* "$1"/..?*; do
   [ -e "$child" ] || continue
   check_pairs "$child" "$2/$(basename "$child")"
  done
 else
  [ ! -e "$2" ] || [ -f "$2" ] || fail "Konflikt plik/katalog: $2"
 fi
}
for section in agents commands skills; do
 check_tree "$src/.opencode/$section"
 if [ "$update" -eq 1 ]; then
  check_tree "$dst/$section"
  check_pairs "$src/.opencode/$section" "$dst/$section"
 fi
done

# Pytaj dopiero po preflight, nadal przed jakimkolwiek zapisem.
if [ "$replace_pointer" -eq 1 ]; then
 printf 'Projekt wskazuje inny toolbox:\n%sNowy toolbox: %s\n' "$conflicts" "$src"
 printf '%s\n' 'Zmiana dotyczy wskaźnika źródła; nie przenosi wiedzy ze starego toolboxa.'
 printf 'Nadpisać? [t/N] '
 answer=''
 IFS= read -r answer || fail 'Anulowano aktualizację; brak odpowiedzi.'
 answer=${answer%"$cr"}
 case $answer in
  t|T) ;;
  *) fail 'Anulowano aktualizację; nic nie zmieniono.' ;;
 esac
fi

backup=''
pending=''
trap '[ -z "$pending" ] || rm -f -- "$pending"' 0
trap 'exit 1' HUP INT TERM
ensure_backup() {
 if [ -z "$backup" ]; then
  backup=$(mktemp -d "$dst/toolbox-backup-$(date +%Y%m%d-%H%M%S)-XXXXXX")
 fi
}
# Rekurencja używa parametrów pozycyjnych, nie wspólnych zmiennych from/to/rel.
copy_update() {
 if [ -d "$1" ]; then
  mkdir -p "$2"
  for entry in "$1"/* "$1"/.[!.]* "$1"/..?*; do
   [ -e "$entry" ] || continue
   copy_update "$entry" "$2/$(basename "$entry")" "$3/$(basename "$entry")"
  done
  return
 fi
 case $3 in
  skills/game-recon/references/engines/*)
   if [ -e "$2" ]; then skipped=$((skipped + 1)); return; fi ;;
 esac
 if [ -f "$2" ]; then
  if cmp -s "$1" "$2"; then skipped=$((skipped + 1)); return; fi
  ensure_backup
  mkdir -p "$backup/$(dirname "$3")"
  cp -p "$2" "$backup/$3"
  changed=$((changed + 1))
 else
  added=$((added + 1))
 fi
 # Zastąp wpis pliku, nie zawartość istniejącego inode (np. hardlinka).
 # Nie jest to transakcja całej instalacji; backup zostaje także po błędzie.
 pending=$(mktemp "$2.toolbox-XXXXXX")
 cp -p "$1" "$pending"
 mv -f "$pending" "$2"
 pending=''
}

copied=0
skipped=0
added=0
changed=0
for section in agents commands skills; do
 mkdir -p "$dst/$section"
 for item in "$src/.opencode/$section/"* "$src/.opencode/$section/".[!.]* "$src/.opencode/$section/"..?*; do
  [ -e "$item" ] || continue
  target="$dst/$section/$(basename "$item")"
  if [ "$update" -eq 1 ]; then
   copy_update "$item" "$target" "$section/$(basename "$item")"
  elif [ -e "$target" ] || [ -L "$target" ]; then
   printf 'Pomijam istniejący: %s\n' "$target"
   skipped=$((skipped + 1))
  else
   cp -R "$item" "$target"
   copied=$((copied + 1))
  fi
 done
done
for pointer in "$new_pointer" "$old_pointer"; do
 if [ -e "$pointer" ]; then
  previous=''
  IFS= read -r previous < "$pointer" || :
  previous=${previous%"$cr"}
  [ "$previous" != "$src" ] || continue
  ensure_backup
  cp -p "$pointer" "$backup/$(basename "$pointer")"
  pending=$(mktemp "$pointer.toolbox-XXXXXX")
  printf '%s\n' "$src" > "$pending"
  mv -f "$pending" "$pointer"
  pending=''
  changed=$((changed + 1))
 elif [ "$pointer" = "$new_pointer" ]; then
  (set -C; printf '%s\n' "$src" > "$pointer")
 fi
done
printf 'Gotowe. Toolbox projektu: %s\n' "$dst"
printf 'Źródło centralnej wiedzy: %s\n' "$src"
if [ "$update" -eq 1 ]; then
 printf 'Pliki: dodano %s; zmieniono %s; pominięto %s.\n' "$added" "$changed" "$skipped"
else
 printf 'Skopiowano elementów: %s; pominięto: %s.\n' "$copied" "$skipped"
fi
[ -z "$backup" ] || printf 'Backup zmienionych plików: %s\n' "$backup"
printf 'Uruchom opencode w katalogu: %s\n' "$project"
# Lista pochodzi z komend faktycznie dostepnych w projekcie (takze wlasnych).
printf 'Komendy:'
found=0
for command_file in "$dst/commands/"*.md; do
 [ -f "$command_file" ] || continue
 command_name=${command_file##*/}
 command_name=${command_name%.md}
 if [ "$found" -eq 1 ]; then printf ','; fi
 printf ' /%s' "$command_name"
 found=1
done
[ "$found" -ne 0 ] || printf ' (brak)'
printf '%s\n' '. Konfiguracja globalna nie została zmieniona.'
