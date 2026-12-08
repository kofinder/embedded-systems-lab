#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
if [[ "$PROJECT_NAME" != vlm_inference ]]; then
    echo 'make download is available in vlm_inference only.' >&2; exit 2
fi
run_python download_model.py
