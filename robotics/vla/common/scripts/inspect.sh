#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_ready
require_file "$MODEL_PATH" 'Run make generate first.'
run_python inspect_model.py
