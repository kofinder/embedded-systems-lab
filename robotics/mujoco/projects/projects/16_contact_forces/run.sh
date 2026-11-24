#!/usr/bin/env bash
set -euo pipefail
THIS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec bash "$THIS/../../scripts/run_project.sh" 16 "$@"
