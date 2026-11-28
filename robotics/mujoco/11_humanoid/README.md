# 11 — Humanoid: introductory whole-body task coordination
A supported torso has one waist hinge plus eight limb joints. Combine a Cartesian left-hand spring/damper task (J^T F) with posture PD and bias compensation across all nine joints. The waist contributes to reaching; posture terms compete with the Cartesian task. This is a supported-body teaching model, not floating-base whole-body balance, task-priority QP or walking. Plot hand_error, hand_x/target_x, hand_z/target_z, waist and max_torque. Try reducing posture gain and inspect tracking versus posture deviation. The target is not guaranteed to be reached exactly because the tasks compete. Next: free base, center-of-mass Jacobian, contact constraints and hierarchical optimization.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
