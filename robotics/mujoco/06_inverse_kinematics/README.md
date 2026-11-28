# 06 — Inverse kinematics: Jacobians and damped least squares
Find joint positions for a Cartesian target (0.35,0.35) m. Compute the translational Jacobian with mj_jacSite; use the X/Y rows and the two joint DOF columns. Update q by alpha J^T (JJ^T + lambda² I)^-1 e with step and joint limits. This is an iterative kinematic solver, not a physical controller. `time` labels iteration samples. Plot ik_error, target_x/tip_x, target_y/tip_y and q1/q2. Expect final error <1 mm for this reachable target. Try a target outside the 0.7 m reach and inspect residual; a nonzero residual is not automatically a software fault. Start near a straight arm and experiment with damping lambda.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
