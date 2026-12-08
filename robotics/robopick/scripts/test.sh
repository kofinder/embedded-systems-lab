#!/usr/bin/env bash
set -euo pipefail
: "${PROJECT_ROOT:?Run make test}"
PYTHONPATH="$PROJECT_ROOT/python" "$PYTHON" "$PROJECT_ROOT/tests/python/test_scene_generation.py"
ctest --test-dir "$BUILD_DIR" --output-on-failure --no-tests=error
PYTHONPATH="$PROJECT_ROOT/python" "$PYTHON" "$PROJECT_ROOT/tests/python/test_model.py" --model "$MODEL"
PYTHONPATH="$PROJECT_ROOT/python" "$PYTHON" "$PROJECT_ROOT/tests/python/test_robot_state.py" --model "$MODEL"
