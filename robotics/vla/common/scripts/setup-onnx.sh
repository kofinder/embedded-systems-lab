#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_tiny
require_python
"$PYTHON" -m pip install -r "$PROJECT_DIR/requirements-onnx.txt"
