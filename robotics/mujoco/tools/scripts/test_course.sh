#!/usr/bin/env bash
# Requires a MuJoCo SDK. Acceptance failures are not compilation failures.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
failures=()
for entry in lessons/[0-9][0-9]_*/lesson.mk; do
    name=$(basename "$(dirname "$entry")")
    echo "=== $name ==="
    make check LESSON="$name"
    modes=("")
    case "$name" in
        02_pendulum) modes=(damped undamped);;
        03_joint_control) modes=(pd pid pd_gravity);;
        10_quadruped) modes=(stand trot);;
    esac
    for mode in "${modes[@]}"; do
        output=course_test${mode:+_$mode}.csv
        make record LESSON="$name" MODE="$mode" OUTPUT="$output"
        if ! make analyze LESSON="$name" MODE="$mode" OUTPUT="$output"; then
            failures+=("$name ${mode:-default}")
        fi
    done
done
if ((${#failures[@]})); then
    printf '\nAcceptance failures (inspect reports; PD tracking failure is expected):\n%s\n' "${failures[@]}" >&2
    exit 1
fi
printf '\nAll course acceptance checks passed.\n'
