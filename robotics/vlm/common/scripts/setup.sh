#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
if [[ -z "${VLM_PYTHON:-}" && ! -x "$PYTHON" ]]; then
    echo "Creating shared VLM environment: $VENV_DIR"
    mkdir -p -- "$(dirname -- "$VENV_DIR")"
    python3 -m venv "$VENV_DIR" || { echo 'Install python3-venv if venv creation failed.' >&2; exit 1; }
fi
require_python
"$PYTHON" -m pip install -r "$COMMON_DIR/requirements.txt"
if [[ "$PROJECT_NAME" == vlm_inference ]]; then
    # Select CPU wheels on a fresh environment; do not force reinstall existing packages.
    "$PYTHON" -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch>=2.5' torchvision
elif [[ "$PROJECT_NAME" == tiny_vlm ]]; then
    "$PYTHON" -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch>=2.5'
fi
if [[ -f "$PROJECT_DIR/requirements.txt" ]]; then
    "$PYTHON" -m pip install -r "$PROJECT_DIR/requirements.txt"
fi
"$PYTHON" -m pip check
