#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ $# -lt 1 ]]; then
  echo "Usage: ./run.sh <01-30> [optional lesson args]" >&2
  echo "Examples: ./run.sh 01 | ./run.sh 25 | ./run.sh 27 --ros | ./run.sh 30 pick the blue box and place on the left" >&2
  exit 2
fi
printf -v NUMBER '%02d' "$((10#$1))" 2>/dev/null || { echo "Invalid lesson number" >&2; exit 2; }
shift
matches=("$ROOT"/projects/"$NUMBER"_*)
[[ ${#matches[@]} -eq 1 && -d "${matches[0]}" ]] || { echo "Project $NUMBER not found" >&2; exit 2; }
PROJECT="${matches[0]}"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
mkdir -p "$ROOT/outputs"
if [[ "$NUMBER" == "25" ]]; then
  mkdir -p "$ROOT/outputs/bin"
  g++ -std=c++17 -O2 -Wall -Wextra -pedantic "$PROJECT/main.cpp" -o "$ROOT/outputs/bin/vla_cpp_controller"
  "$ROOT/outputs/bin/vla_cpp_controller" < "$PROJECT/actions.txt"
elif [[ "$NUMBER" == "29" ]]; then
  if [[ -n "${VLA_PYTHON:-}" ]]; then
    PY="$VLA_PYTHON"
  elif [[ -x "$ROOT/../.venvs/mujoco/bin/python" ]]; then
    PY="$ROOT/../.venvs/mujoco/bin/python"
  else
    PY="python3"
  fi
  "$PY" "$PROJECT/main.py" "$@"
else
  "${VLA_PYTHON:-python3}" "$PROJECT/main.py" "$@"
fi
