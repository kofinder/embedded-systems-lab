#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ $# -lt 1 ]]; then
  echo "Usage: ./run.sh PROJECT_NUMBER [optional command]" >&2
  echo "Example: ./run.sh 04" >&2
  echo "Example: ./run.sh 25 wave" >&2
  exit 2
fi
NUMBER="$1"
shift
if [[ ! "$NUMBER" =~ ^[0-9]{1,2}$ ]]; then
  echo "Project must be a number from 1 to 25" >&2
  exit 2
fi
printf -v PADDED '%02d' "$((10#$NUMBER))"
shopt -s nullglob
matches=("$ROOT/projects/${PADDED}_"*)
if [[ ${#matches[@]} -ne 1 || ! -d "${matches[0]}" ]]; then
  echo "Project $PADDED not found" >&2
  exit 2
fi
PROJECT="${matches[0]}"

# Override with MUJOCO_PYTHON=/path/to/bin/python if needed.
WORKSPACE="$(cd "$ROOT/.." && pwd)"
if [[ -n "${MUJOCO_PYTHON:-}" ]]; then
  PYTHON="$MUJOCO_PYTHON"
elif [[ -x "$WORKSPACE/.venvs/mujoco/bin/python" ]]; then
  PYTHON="$WORKSPACE/.venvs/mujoco/bin/python"
elif [[ -x "$ROOT/.venvs/mujoco/bin/python" ]]; then
  PYTHON="$ROOT/.venvs/mujoco/bin/python"
else
  PYTHON="python3"
fi
if ! MUJOCO_PKG="$($PYTHON -c 'import mujoco; from pathlib import Path; print(Path(mujoco.__file__).resolve().parent)' 2>/dev/null)"; then
  echo "MuJoCo not importable using $PYTHON" >&2
  echo "Install it in your robotics/.venvs/mujoco, or set MUJOCO_PYTHON." >&2
  exit 1
fi
if [[ ! -f "$MUJOCO_PKG/include/mujoco/mujoco.h" ]]; then
  echo "Missing native MuJoCo headers under $MUJOCO_PKG" >&2
  exit 1
fi
if ! command -v cmake >/dev/null || ! command -v ninja >/dev/null; then
  echo "Install build dependencies: sudo apt install cmake ninja-build g++" >&2
  exit 1
fi
BUILD="$ROOT/.build/$PADDED"
cmake -S "$PROJECT" -B "$BUILD" -G Ninja \
  -DCMAKE_BUILD_TYPE=Debug -DMUJOCO_PKG="$MUJOCO_PKG"
cmake --build "$BUILD"
cd "$PROJECT"
exec "$BUILD/lesson" "$PROJECT/model.xml" "$@"
