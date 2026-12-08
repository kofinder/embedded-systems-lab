#!/usr/bin/env bash
# Compatibility entry point; use the root Makefile for selection and defaults.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)
[[ $# -ge 1 ]] || { echo 'Usage: run_project.sh NAME [MODE]' >&2; exit 2; }
args=(run "LESSON=$1")
if [[ $# -ge 2 ]]; then args+=("MODE=$2"); fi
exec make -C "$root" "${args[@]}"
