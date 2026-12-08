#!/usr/bin/env bash
# Shared environment. Called by the local lab Makefile.
COMMON_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
ONNX_DIR="$(cd -- "$COMMON_DIR/.." && pwd)"
ROBOTICS_DIR="$(cd -- "$ONNX_DIR/.." && pwd)"
: "${PROJECT_DIR:?Run this command through a lab Makefile}"
: "${PROJECT_NAME:?Run this command through a lab Makefile}"
PROJECT_DIR="$(cd -- "$PROJECT_DIR" && pwd)"
# A lab must be an immediate child of onnx/, not the root or common/.
LAB_FOLDER="$(basename -- "$PROJECT_DIR")"
if [[ "$(dirname -- "$PROJECT_DIR")" != "$ONNX_DIR" ||
      ( "$LAB_FOLDER" != "$PROJECT_NAME" && "$LAB_FOLDER" != [0-9][0-9]_"$PROJECT_NAME" ) ||
      "$PROJECT_NAME" == common || ! "$PROJECT_NAME" =~ ^[a-zA-Z0-9_-]+$ ]]; then
    echo "Invalid lab: $PROJECT_DIR ($PROJECT_NAME)" >&2
    exit 2
fi
PYTHON="${ONNX_PYTHON:-$ROBOTICS_DIR/.venvs/onnx/bin/python}"
ORT_ROOT="${ONNXRUNTIME_ROOT:-$ROBOTICS_DIR/third_party/onnxruntime}"
MODEL_PATH="$PROJECT_DIR/model/$PROJECT_NAME.onnx"
APP_PATH="$PROJECT_DIR/build/${PROJECT_NAME}_demo"
require_python() {
    if [[ ! -x "$PYTHON" ]]; then
        printf 'Python not found: %s\nSet ONNX_PYTHON to your shared Python executable.\n' "$PYTHON" >&2
        exit 1
    fi
}
require_file() {
    if [[ ! -f "$1" ]]; then
        printf 'Missing: %s\n%s\n' "$1" "$2" >&2
        exit 1
    fi
}
run_python() {
    require_python
    require_file "$PROJECT_DIR/src/$1" "Implement this lesson source first."
    "$PYTHON" "$PROJECT_DIR/src/$1"
}
