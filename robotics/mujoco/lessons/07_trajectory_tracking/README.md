# 07 — Trajectory tracking
A quintic time scaling moves both joints from zero to (0.9,-0.7) rad over 2 s and then holds. The reference velocity is the derivative of the polynomial. Use position/velocity feedback plus generalized bias feedforward. Plot both target/actual pairs, errors and torques. Compare RMSE, peak torque and final error. Try 1 s vs 2 s motion (update the velocity derivative too); faster movement requires more torque. This example uses joint-space references, not collision-free motion planning. It does not include inertia feedforward.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
