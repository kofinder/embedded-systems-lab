#!/usr/bin/env bash
COMMON_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
INTEGRATION_DIR="$(dirname "$COMMON_DIR")"
ROBOTICS_DIR="$(dirname "$INTEGRATION_DIR")"
: "${PROJECT_DIR:?Use the lab Makefile}" "${PROJECT_NAME:?Use the lab Makefile}"
PROJECT_DIR="$(cd -- "$PROJECT_DIR" && pwd)"
[[ "$(dirname "$PROJECT_DIR")" == "$INTEGRATION_DIR" && "$(basename "$PROJECT_DIR")" == "$PROJECT_NAME" && "$PROJECT_NAME" != common ]] || { echo 'Invalid lab directory' >&2; exit 2; }
VENV_DIR="$ROBOTICS_DIR/.venvs/vlm_onnx"
PYTHON="${VLM_ONNX_PYTHON:-$VENV_DIR/bin/python}"
ORT_ROOT="${ONNXRUNTIME_ROOT:-$ROBOTICS_DIR/third_party/onnxruntime}"
MODEL_PATH="$PROJECT_DIR/model/$PROJECT_NAME.onnx"
APP_PATH="$PROJECT_DIR/build/${PROJECT_NAME}_demo"
export VLM_SOURCE="${VLM_SOURCE:-$ROBOTICS_DIR/vlm/tiny_vlm}"
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1
require_python() { [[ -x "$PYTHON" ]] || { echo "Python missing: $PYTHON; run make setup" >&2; exit 1; }; }
require_file() { [[ -f "$1" ]] || { printf 'Missing: %s\n%s\n' "$1" "$2" >&2; exit 1; }; }
run_python() { require_python; "$PYTHON" "$PROJECT_DIR/src/$1" "${@:2}"; }
