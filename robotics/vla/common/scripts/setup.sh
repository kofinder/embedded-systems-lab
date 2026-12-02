#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
if [[ -z "${VLA_PYTHON:-}" && ! -x "$PYTHON" ]]; then
    mkdir -p -- "$(dirname -- "$VENV_DIR")"
    python3 -m venv "$VENV_DIR"
fi
require_python
if [[ "$PROJECT_NAME" == tiny_vla ]]; then
    if ! "$PYTHON" -c 'import torch; assert tuple(map(int, torch.__version__.split("+")[0].split(".")[:2])) >= (2,6)' 2>/dev/null; then
        "$PYTHON" -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch>=2.6'
    fi
    "$PYTHON" -m pip install -r "$PROJECT_DIR/requirements.txt"
fi
if [[ "$PROJECT_NAME" == tiny_vla ]]; then "$PYTHON" -m pip check; fi
printf 'VLA Python: %s\n' "$PYTHON"
