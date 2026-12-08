#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
source env.sh
./check_environment.sh
for project in 01-* 02-* 03-* 04-* 06-* 08-* 09-* 11-* 13-*; do
  printf '\n=== %s ===\n' "$project"
  "$project/run.sh"
done
echo 'Core sequence finished.'
