#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
rm -rf -- "$PROJECT_DIR/build"
rm -f -- "$MODEL_PATH"
if [[ "$PROJECT_NAME" == vlm_inference ]]; then rm -f -- "$PROJECT_DIR/model/scene.png"; fi
if [[ "$PROJECT_NAME" == tiny_vlm ]]; then
    rm -f -- "$PROJECT_DIR/model/tiny_vlm.pt" "$PROJECT_DIR/dataset/train.txt" "$PROJECT_DIR/dataset/test.txt" "$PROJECT_DIR/dataset/sample.ppm"
fi
find "$PROJECT_DIR/src" -type d -name __pycache__ -prune -exec rm -rf -- {} +
printf 'Cleaned generated artifacts for %s.\n' "$PROJECT_NAME"
