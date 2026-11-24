#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
python3 - <<'PYTEST'
import ast
from pathlib import Path
root = Path.cwd()
scripts = sorted((root / 'projects').glob('*/main.py'))
assert len(scripts) == 30, len(scripts)
for f in scripts:
    ast.parse(f.read_text(), filename=str(f))
print('30 project Python files: syntax OK')
PYTEST
for i in {01..10}; do ./run.sh "$i" >/dev/null; done
printf '10 local lessons: PASS\n'
test -s outputs/01_usd_primitives/scene.usda
test -s outputs/09_vla_dataset/demonstrations.jsonl
printf 'Offline output checks: PASS\n'
echo 'Isaac Sim projects 11-30 require a separate real GPU runtime test.'
