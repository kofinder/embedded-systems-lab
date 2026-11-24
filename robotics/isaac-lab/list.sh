#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
python3 - <<'CODE'
import json
for row in json.load(open('course.json',encoding='utf-8')):
    print(f"{row['number']:02d}  {row['name']:<44} [{row['kind']}]")
CODE
