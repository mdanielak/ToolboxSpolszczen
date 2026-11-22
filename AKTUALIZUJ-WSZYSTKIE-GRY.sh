#!/bin/sh
set -eu
toolbox_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$toolbox_dir/tools/install_toolbox_all.py" --wszystkie-gry "$@"
