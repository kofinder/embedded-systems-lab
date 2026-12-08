#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
# Deliberately ignore external path variables for destructive operations.
cmake -E rm -rf "$ROOT/build" "$ROOT/ros2/build" "$ROOT/ros2/install" "$ROOT/ros2/log"
cmake -E rm -f "$ROOT/MUJOCO_LOG.TXT"
find "$ROOT/python" "$ROOT/tests" -type d \( -name __pycache__ -o -name .pytest_cache \) -prune -exec rm -rf {} +
