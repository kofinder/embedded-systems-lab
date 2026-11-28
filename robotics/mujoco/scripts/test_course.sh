#!/usr/bin/env bash
# Run on a host with a native SDK or a MuJoCo Python wheel.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
for project in 01_free_fall 02_pendulum 03_joint_control 04_double_pendulum 05_robot_arm 06_inverse_kinematics 07_trajectory_tracking 08_gripper 09_mobile_robot 10_quadruped 11_humanoid 12_mpc; do
    echo "=== $project ==="
    make check LESSON="$project"
    modes=("")
    case "$project" in
        02_pendulum) modes=(damped undamped);;
        03_joint_control) modes=(pd pid pd_gravity);;
        10_quadruped) modes=(stand trot);;
    esac
    for mode in "${modes[@]}"; do
        output=course_test${mode:+_$mode}.csv
        make record LESSON="$project" MODE="$mode" OUTPUT="$output"
        if ! make analyze LESSON="$project" MODE="$mode" OUTPUT="$output"; then
            echo "Acceptance test failed: $project $mode (inspect CSV and validator output)" >&2
        fi
    done
done
