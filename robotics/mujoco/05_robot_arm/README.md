# 05 — Robot arm: forward kinematics
Planar 2R arm, link lengths 0.4 and 0.3 m, rotating about Z at z=0.65 m. Set qpos then call mj_forward; compare the tip site to x=L1 cos(q1)+L2 cos(q1+q2), y=L1 sin(q1)+L2 sin(q1+q2). This is a kinematic sweep: the time column labels samples, not integrated physics. Plot analytic_x and tip_x, analytic_y and tip_y, and fk_error. Expect agreement within 1e-8 m with the supplied geometry. In Studio, manipulate the joints to inspect the reachable workspace. Change a link length in XML and update the independent formula; verify the test detects a mismatch.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
