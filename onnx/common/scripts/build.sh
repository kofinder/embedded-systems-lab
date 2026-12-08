#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_file "$PROJECT_DIR/src/main.cpp" "Implement the C++ lesson first."
cmake -S "$PROJECT_DIR" -B "$PROJECT_DIR/build" \
    -U ONNXRUNTIME_INCLUDE_DIR -U ONNXRUNTIME_LIBRARY \
    -DONNXRUNTIME_ROOT="$ORT_ROOT" -DCMAKE_BUILD_TYPE=Release
cmake --build "$PROJECT_DIR/build" --parallel
