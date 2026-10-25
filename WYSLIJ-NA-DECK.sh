#!/usr/bin/env bash
# Przesyła rozpakowany folder spolszczenia; instalacja jest opcjonalna.
set -o pipefail

usage() {
    printf 'Użycie: bash %s FOLDER [--host HOST] [--install] [--game ŚCIEŻKA]\n' "${0##*/}"
    printf 'Domyślnie tylko wysyła folder. FOLDER musi zawierać instaluj.sh (nie ZIP).\n'
}

error() { printf 'Błąd: %s\n' "$*" >&2; exit 2; }

if [[ ${1:-} == -h || ${1:-} == --help ]]; then
    usage
    exit 0
fi
[[ $# -gt 0 ]] || { usage >&2; error 'Podaj rozpakowany folder.'; }
package=$1
shift
host=${DECK_HOST:-steamdeck}
install=0
game=''
game_given=0
while (( $# )); do
    case $1 in
        --host)
            (( $# >= 2 )) || error '--host wymaga nazwy hosta.'
            host=$2; shift 2 ;;
        --install)
            install=1; shift ;;
        --game)
            (( $# >= 2 )) || error '--game wymaga ścieżki.'
            game=$2; game_given=1; shift 2 ;;
        *) error "Nieznana opcja: $1" ;;
    esac
done
(( !game_given || install )) || error '--game wymaga --install.'
[[ -n $host && $host != -* && $host =~ ^[a-zA-Z0-9_.@-]+$ ]] || error 'Nieprawidłowy host SSH.'
(( !game_given )) || [[ $game == /* ]] || error 'Podaj bezwzględną ścieżkę gry na Decku.'
[[ $package != *$'\n'* && $package != *$'\r'* && $game != *$'\n'* && $game != *$'\r'* ]] || error 'Ścieżki nie mogą zawierać znaków nowej linii.'
[[ -d $package && ! -L $package ]] || error 'Podaj rozpakowany folder (nie ZIP ani dowiązanie).'
[[ -f $package/instaluj.sh && ! -L $package/instaluj.sh ]] || error 'W folderze brakuje zwykłego instaluj.sh.'
for tool in ssh scp tee mktemp find basename rm; do
    command -v "$tool" >/dev/null 2>&1 || error "Brak wymaganego programu: $tool"
done
absolute_package=$(cd -P -- "$package" && pwd -P) || error 'Nie można odczytać ścieżki folderu.'
# Bezwzględna ścieżka nie może zostać zinterpretowana jako opcja find (np. -delete).
links=$(find "$absolute_package" -type l -exec printf x \; -quit) || error 'Nie można sprawdzić dowiązań w folderze.'
[[ -z $links ]] || error 'Folder zawiera dowiązania symboliczne.'
package_name=$(basename -- "$absolute_package") || error 'Nie można odczytać nazwy folderu.'

log=$(mktemp "${TMPDIR:-/tmp}/deck-upload.XXXXXXXX.log") || error 'Nie można utworzyć logu.'
remote_out=$(mktemp "${TMPDIR:-/tmp}/deck-upload-output.XXXXXXXX") || error "Nie można utworzyć pliku pomocniczego; log: $log"
trap 'rm -f -- "$remote_out"' EXIT
printf 'Log: %s\n' "$log"

note() {
    printf '%s\n' "$*" | tee -a "$log"
    local -a result=("${PIPESTATUS[@]}")
    (( result[0] == 0 && result[1] == 0 )) || { printf 'Błąd zapisu logu: %s\n' "$log" >&2; exit 1; }
}
fail() {
    local code=$1
    shift
    note "Błąd: $* (kod $code). Log: $log"
    exit "$code"
}

# Tylko stałe znaki i ścieżki są wysyłane do pierwszego zdalnego polecenia.
note 'Etap: tworzenie zdalnego katalogu.'
ssh -nT "$host" 'umask 077; mkdir -p -- /home/deck/Downloads/Spolszczenia && mktemp -d /home/deck/Downloads/Spolszczenia/upload.XXXXXXXX' 2>>"$log" | tee "$remote_out" | tee -a "$log"
result=("${PIPESTATUS[@]}")
(( result[1] == 0 && result[2] == 0 )) || fail 1 'Nie udało się zapisać wyniku SSH'
(( result[0] == 0 )) || fail "${result[0]}" 'Nie udało się utworzyć zdalnego katalogu'

# read -d '' czyta również końcowe nowe linie i wykrywa bajt NUL.
if IFS= read -r -d '' remote_data < "$remote_out"; then
    fail 1 'Nieprawidłowa odpowiedź zdalnego hosta (NUL)'
fi
remote_try=${remote_data%$'\n'}
[[ $remote_try =~ ^/home/deck/Downloads/Spolszczenia/upload\.[a-zA-Z0-9]+$ && ( $remote_data == "$remote_try" || $remote_data == "$remote_try"$'\n' ) ]] || fail 1 'Nieprawidłowa odpowiedź zdalnego hosta'

note "Etap: przesyłanie folderu do $remote_try/."
scp -r -- "$absolute_package" "$host:$remote_try/" 2>&1 | tee -a "$log"
result=("${PIPESTATUS[@]}")
(( result[1] == 0 )) || fail 1 'Nie udało się zapisać logu transferu'
(( result[0] == 0 )) || fail "${result[0]}" 'Przesyłanie nie powiodło się; instalacja nie została uruchomiona'

if (( !install )); then
    note "Wysłano: $remote_try/$package_name"
    exit 0
fi

# POSIX shell quoting dla polecenia interpretowanego przez zdalny login shell.
quote_posix() {
    local quoted=${1//\'/\'\\\'\'}
    printf "'%s'" "$quoted"
}
remote_dir=$(quote_posix "$remote_try/$package_name")
install_command="cd -- $remote_dir && exec bash ./instaluj.sh"
if (( game_given )); then
    quoted_game=$(quote_posix "$game")
    install_command+=" --game $quoted_game"
fi
note 'Etap: uruchamianie instalatora na Decku.'
ssh -nT "$host" "$install_command" 2>&1 | tee -a "$log"
result=("${PIPESTATUS[@]}")
(( result[1] == 0 )) || fail 1 'Nie udało się zapisać logu instalacji'
(( result[0] == 0 )) || fail "${result[0]}" 'Instalator nie powiódł się'
note 'Instalacja zakończona.'
