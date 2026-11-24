#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
python3 - <<'CODE'
from pathlib import Path
import ast, json
P=Path('projects')
projects=json.loads(Path('course.json').read_text())
assert len(projects)==30
for x in projects:
    folder=P/f"{x['number']:02d}_{x['slug']}"
    assert (folder/'README.md').exists(), folder
    for f in folder.glob('*.py'):
        ast.parse(f.read_text())
print('30 project manifests, READMEs and Python AST checks: OK')
CODE
for n in $(seq -w 1 20); do
  echo "=== TEST $n ==="
  "$ROOT/run.sh" "$n" > /dev/null
done
for n in $(seq -w 21 30); do
  bash -n "$ROOT"/projects/"$n"_*/isaac_lab.sh
done
bash -n "$ROOT/run.sh" "$ROOT/list.sh" "$ROOT/verify.sh"
echo 'Offline execution 01-20, C++ compilation 19-20, and shell syntax 21-30: PASSED'
echo 'Isaac Lab runtime 21-30 must be validated on the target Isaac Lab installation.'
