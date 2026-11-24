#!/usr/bin/env bash
set -euo pipefail
COURSE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export COURSE_ROOT
export PYTHONPATH="$COURSE_ROOT${PYTHONPATH:+:$PYTHONPATH}"
if [ "$#" -eq 0 ]; then
  echo 'Usage: ./run.sh PROJECT_NUMBER [optional arguments]'
  echo 'Example: ./run.sh 01'
  echo 'For all projects: ./list.sh'
  exit 2
fi
id="$(printf '%02d' "$((10#$1))")"
shift
case "$id" in
  0[1-9]|1[0-8])
    match=("$COURSE_ROOT"/projects/"$id"_*/main.py)
    if [ ! -f "${match[0]}" ]; then echo "Missing project $id" >&2; exit 2; fi
    exec python3 "${match[0]}" "$@"
    ;;
  19|20)
    match=("$COURSE_ROOT"/projects/"$id"_*/main.cpp)
    if [ ! -f "${match[0]}" ]; then echo "Missing project $id" >&2; exit 2; fi
    folder="$(dirname "${match[0]}")"
    mkdir -p "$COURSE_ROOT/outputs/$(basename "$folder")"
    binary="$COURSE_ROOT/outputs/$(basename "$folder")/main"
    g++ -std=c++17 -O2 -Wall -Wextra -Werror "${match[0]}" -o "$binary"
    if [ "$id" = '20' ]; then
      exec "$binary" "$folder/weights.txt"
    else
      exec "$binary" "$COURSE_ROOT/outputs/$(basename "$folder")/safe_action.csv"
    fi
    ;;
  2[1-9]|30)
    match=("$COURSE_ROOT"/projects/"$id"_*/isaac_lab.sh)
    if [ ! -f "${match[0]}" ]; then echo "Missing project $id" >&2; exit 2; fi
    ISAACLAB_ROOT="${ISAACLAB_ROOT:-$(cd "$COURSE_ROOT/.." && pwd)/third_party/IsaacLab}"
    if [ ! -f "$ISAACLAB_ROOT/pyproject.toml" ]; then
      echo "Isaac Lab checkout not found: $ISAACLAB_ROOT" >&2
      echo 'Set ISAACLAB_ROOT=/absolute/path/to/IsaacLab' >&2; exit 2
    fi
    if ! command -v uv >/dev/null 2>&1; then
      echo 'uv missing; install: curl -LsSf https://astral.sh/uv/install.sh | sh' >&2; exit 2
    fi
    cd "$ISAACLAB_ROOT"
    exec bash "${match[0]}" "$@"
    ;;
  *) echo "Project $id not found (01..30)" >&2; exit 2;;
esac
