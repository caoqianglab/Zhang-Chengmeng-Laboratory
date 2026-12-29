#!/bin/sh
# Run from a source checkout on Linux. Keep the environment inside the ignored .venv.
set -eu
here=$(dirname -- "$(readlink -f -- "$0")")
root=$(cd -- "$here/../.." && pwd -P)
python=${ZCL_PYTHON:-python3}
venv="$here/.venv"
if [ ! -x "$venv/bin/python" ]; then
    "$python" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else "Python 3.11 or newer is required.")'
    "$python" -m venv "$venv"
fi
if ! cmp -s "$root/requirements.txt" "$venv/zcl-requirements.txt"; then
    "$venv/bin/python" -m pip install --only-binary=:all: -r "$root/requirements.txt"
    "$venv/bin/python" -m pip check
    cp "$root/requirements.txt" "$venv/zcl-requirements.txt"
fi
exec "$venv/bin/python" -I -B "$here/host.py" "$@"
