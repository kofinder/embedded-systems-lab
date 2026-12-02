#!/usr/bin/env bash
COMMON_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
VLM_DIR="$(cd -- "$COMMON_DIR/.." && pwd)"
ROBOTICS_DIR="$(cd -- "$VLM_DIR/.." && pwd)"
: "${PROJECT_DIR:?Run through a lab Makefile}"
: "${PROJECT_NAME:?Run through a lab Makefile}"
PROJECT_DIR="$(cd -- "$PROJECT_DIR" && pwd)"
if [[ "$(dirname -- "$PROJECT_DIR")" != "$VLM_DIR" || "$(basename -- "$PROJECT_DIR")" != "$PROJECT_NAME" || "$PROJECT_NAME" == common || ! "$PROJECT_NAME" =~ ^[a-zA-Z0-9_-]+$ ]]; then
    echo "Invalid lab: $PROJECT_DIR" >&2; exit 2
fi
VENV_DIR="$ROBOTICS_DIR/.venvs/vlm"
PYTHON="${VLM_PYTHON:-$VENV_DIR/bin/python}"
MODEL_PATH="$PROJECT_DIR/model/$PROJECT_NAME.txt"
APP_PATH="$PROJECT_DIR/build/${PROJECT_NAME}_demo"
export LLAMA_CPP_ROOT="${LLAMA_CPP_ROOT:-$ROBOTICS_DIR/third_party/llama.cpp}"
# Keep standalone VLM labs independent of ROS and other workspaces.
unset PYTHONHOME
export PYTHONPATH="$COMMON_DIR"
export PYTHONNOUSERSITE=1
require_python() {
    if [[ ! -x "$PYTHON" ]]; then
        printf 'Python not found: %s\nRun make setup or set VLM_PYTHON to an absolute executable path.\n' "$PYTHON" >&2; exit 1
    fi
}
require_file() { if [[ ! -f "$1" ]]; then printf 'Missing: %s\n%s\n' "$1" "$2" >&2; exit 1; fi; }
run_python() { require_python; require_file "$PROJECT_DIR/src/$1" 'Missing lesson source.'; "$PYTHON" "$PROJECT_DIR/src/$1"; }
