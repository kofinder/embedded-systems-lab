#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for f in "$ROOT"/projects/*/README.md; do
    name="$(head -n 1 "$f" | sed 's/^# Project //')"
    printf '%s\n' "$name"
done
