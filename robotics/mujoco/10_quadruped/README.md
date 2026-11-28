# 10 — Quadruped: standing and gait experiment
Eight actuated sagittal joints, free-floating torso, contact feet. Start from a crouched stance. `MODE=stand` holds joint targets; `MODE=trot` adds diagonal phase-offset periodic commands. These are deliberately simple joint PD + bias experiments, not a validated walking controller. No base attitude feedback, foot placement planning or contact force optimization is included. A fall is logged and terminates the run; do not interpret a finite CSV as successful walking.

Run `make record MODE=stand`, then `make record MODE=trot`, `make plot MODE=trot`, `make analyze MODE=trot`. Plot base height, x/y displacement, fallen, contacts and front-left target/actual. Check height and torque limits. Compare gait frequency and amplitude; a stable stand is the first objective. Falling or negligible forward displacement are legitimate experimental outcomes. Next steps: IMU feedback, swing/stance trajectories, foot Jacobians and ground reaction force allocation.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
