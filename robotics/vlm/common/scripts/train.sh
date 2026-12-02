#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
if [[ "$PROJECT_NAME" != tiny_vlm ]]; then
    echo 'make train is available in tiny_vlm only.' >&2; exit 2
fi
run_python train_model.py
