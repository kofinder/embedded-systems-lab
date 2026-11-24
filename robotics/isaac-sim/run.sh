#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ $# -lt 1 ]]; then
    echo "Usage: ./run.sh <01..30> [script args]"
    echo "Use ./list.sh to see all projects."
    exit 2
fi
N="$1"; shift
if [[ "$N" =~ ^[0-9]{1,2}$ ]]; then
    printf -v N '%02d' "$((10#$N))"
else
    echo "Project must be a number (01-30)" >&2; exit 2
fi
NUM=$((10#$N))
if (( NUM < 1 || NUM > 30 )); then echo "Project 01-30 only" >&2; exit 2; fi
PROJECT=("$ROOT"/projects/"$N"_*)
if [[ ! -f "${PROJECT[0]}/main.py" ]]; then echo "Project missing" >&2; exit 2; fi
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
if (( NUM <= 10 )); then
    exec "${LOCAL_PYTHON:-python3}" "${PROJECT[0]}/main.py" "$@"
fi
if [[ -z "${ISAACSIM_PYTHON:-}" ]]; then
    echo "Project $N requires Isaac Sim 6.2's python.sh on a supported RTX GPU." >&2
    echo 'Example: export ISAACSIM_PYTHON="$HOME/isaacsim/python.sh"' >&2
    echo 'Then: ./run.sh '"$N" >&2
    exit 3
fi
if [[ ! -x "$ISAACSIM_PYTHON" ]]; then
    echo "Not executable: $ISAACSIM_PYTHON" >&2
    exit 3
fi
exec "$ISAACSIM_PYTHON" "${PROJECT[0]}/main.py" "$@"
