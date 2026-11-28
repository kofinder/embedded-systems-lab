#!/usr/bin/env bash
# Compatibility entry point for the current named-lesson layout.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
[[ $# -ge 1 ]] || { echo 'Usage: run_project.sh LESSON [MODE]' >&2; exit 2; }
exec bash "$root/lesson.sh" run "$1" models/robot.xml "${2:-}"
