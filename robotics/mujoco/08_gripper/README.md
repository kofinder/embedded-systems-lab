# 08 — Gripper: contact and force control
A single sliding finger presses a fixed object (a simplified force-control test fixture, not a two-finger grasp or lifting simulation). A touch sensor sums normal contact forces inside its site volume. Approach with a bounded force, then adjust the command according to the measured force error. Plot contact_force/target_force, position, command and contacts. Observe the transition from free motion to contact and whether the final force approaches 4 N; check the sampled force and command limits. Try changing contact softness or reference force. A fixed object isolates normal contact; frictional grasp stability is a later exercise.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
