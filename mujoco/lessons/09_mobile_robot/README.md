# 09 — Mobile robot: differential drive
This introductory model is ideal no-slip planar odometry, not a traction simulation. Wheel radius 0.06 m, track 0.32 m, left/right angular speeds 3 and 5 rad/s. Compute v=r(wR+wL)/2, yaw rate=r(wR-wL)/track and integrate the constant-speed circular arc into the MJCF joint positions. Compare with an independent analytic circle and plot x vs y in an XY plot. Expected v=0.24 m/s, yaw rate=0.375 rad/s. Try equal wheel speeds (implement the straight-line omega=0 branch before doing so), then opposite speeds. Later replace kinematic updates with wheel actuators, a free body and contact friction to test slip and odometry error.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
