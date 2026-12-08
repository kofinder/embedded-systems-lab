#!/usr/bin/env bash
COMMON_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
VLA_DIR="$(cd -- "$COMMON_DIR/.." && pwd)"
ROBOTICS_DIR="$(cd -- "$VLA_DIR/.." && pwd)"
: "${PROJECT_DIR:?Run through a lab Makefile}"
: "${PROJECT_NAME:?Run through a lab Makefile}"
PROJECT_DIR="$(cd -- "$PROJECT_DIR" && pwd)"
if [[ "$(dirname -- "$PROJECT_DIR")" != "$VLA_DIR" || ! "$(basename -- "$PROJECT_DIR")" =~ ^([0-9]{2}_)?${PROJECT_NAME}$ || "$PROJECT_NAME" == common || ! "$PROJECT_NAME" =~ ^[a-zA-Z0-9_-]+$ ]]; then
    echo "Invalid lab: $PROJECT_DIR" >&2; exit 2
fi
VENV_DIR="$ROBOTICS_DIR/.venvs/vla"
PYTHON="${VLA_PYTHON:-$VENV_DIR/bin/python}"
MODEL_PATH="$PROJECT_DIR/model/$PROJECT_NAME.txt"
if [[ "$PROJECT_NAME" == tiny_vla ]]; then MODEL_PATH="$PROJECT_DIR/model/tiny_vla.csv"; fi
APP_PATH="$PROJECT_DIR/build/${PROJECT_NAME}_demo"
unset PYTHONHOME
export PYTHONPATH="$COMMON_DIR"
export PYTHONNOUSERSITE=1
require_python() {
    if [[ ! -x "$PYTHON" ]]; then
        printf 'Python not found: %s\nRun make setup or set VLA_PYTHON to an absolute executable path.\n' "$PYTHON" >&2; exit 1
    fi
}
require_file() { if [[ ! -f "$1" ]]; then printf 'Missing: %s\n%s\n' "$1" "$2" >&2; exit 1; fi; }
require_ready() { if [[ "${LAB_STATUS:-planned}" != ready ]]; then echo "Lab $PROJECT_NAME is planned; see README.md." >&2; exit 2; fi; }
require_tiny() { if [[ "$PROJECT_NAME" != tiny_vla ]]; then echo 'This target is available in tiny_vla only.' >&2; exit 2; fi; }
run_python() { require_ready; require_python; require_file "$PROJECT_DIR/src/$1" 'Missing lesson source.'; "$PYTHON" "$PROJECT_DIR/src/$1"; }
