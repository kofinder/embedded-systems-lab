#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
python3 -m unittest discover -s tests -q
for n in $(seq -w 1 30); do
  if [[ "$n" == 29 ]]; then
    if ! "${VLA_PYTHON:-python3}" -c 'import mujoco' >/dev/null 2>&1 && [[ ! -x ../.venvs/mujoco/bin/python ]]; then
      echo "SKIP $n (MuJoCo Python not installed in test runtime)"
      continue
    fi
  fi
  echo "Running lesson $n ..."
  ./run.sh "$n" > /dev/null
  echo "PASS $n"
done
