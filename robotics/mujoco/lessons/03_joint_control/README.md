# 03 — Joint control (PD, PID, gravity compensation)
Compare the three controllers on the same single-hinge torque-driven pendulum. Read `../../include/controllers/PDController.hpp`, `../../include/controllers/PIDController.hpp` and `src/main.cpp`.

- PD: torque = 20(target-q) - 2v. Gravity causes a stationary error near 0.088 rad.
- PID: add the accumulated error, with anti-windup. Expect near-zero stationary error after settling.
- PD + bias compensation: use `qfrc_bias` for feedforward; the motor has unit gear.

```bash
make studio
make record MODE=pd
make record MODE=pid
make record MODE=pd_gravity
make analyze MODE=pd
make analyze MODE=pid
make analyze MODE=pd_gravity
make plot MODE=pid
```
PD is expected to fail the 0.01 rad target acceptance test; this is a performance failure, not necessarily a physics failure. Overlay position, error and torque for all three runs. Change Kp, Kd, Ki independently; update validator assumptions if you change gains. Report final error, peak torque and settling time.
