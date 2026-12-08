#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
rm -rf -- "$PROJECT_DIR/build"
rm -f -- "$MODEL_PATH"
if [[ "$PROJECT_NAME" == tiny_vla ]]; then
    rm -f -- "$PROJECT_DIR/model/policy.pt" "$PROJECT_DIR/model/policy.onnx" "$PROJECT_DIR/model/policy.onnx.data" "$PROJECT_DIR/dataset/train.npz" "$PROJECT_DIR/dataset/test.npz"
fi
find "$PROJECT_DIR/src" -type d -name __pycache__ -prune -exec rm -rf -- {} +
printf 'Cleaned generated artifacts for %s.\n' "$PROJECT_NAME"
