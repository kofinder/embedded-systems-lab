# Lesson 02 — Passive pendulum

**Goal:** learn a hinge joint, angular state, forward kinematics, damping and energy before implementing PD/PID in lesson 03.

```bash
make studio # select released keyframe in Studio, then run
make record MODE=damped
make analyze MODE=damped
make plot MODE=damped
make record MODE=undamped
make analyze MODE=undamped
make plot MODE=undamped
```

A 1 kg capsule has endpoint spacing 0.55 m and radius 0.045 m, pivot height 0.7 m, hinge axis +Y, gravity -9.81 m/s² and RK4 integration at 0.002 s. Initial pose: 0.8 rad with zero velocity; the `released` keyframe is loaded by C++. Default joint damping is 0.2 Nm·s/rad. `MODE=undamped` sets damping to zero in C++ only; Studio uses XML damping unless edited separately. There is deliberately no motor or joint limit; the capsule cannot touch the floor.

## Theory

I*qddot + b*qdot + m*g*0.275*sin(q) = 0. I is capsule inertia about the hinge, calculated by MuJoCo. End site x=-0.55*sin(q), z=0.7-0.55*cos(q). Mechanical energy E=T+V decreases with damping: dE/dt=-b*qdot². Without damping, mechanical energy should be conserved up to numerical error. With damping, E plus integrated dissipated work should remain approximately constant.

## PlotJuggler

Overlay position from both modes; plot velocity and acceleration separately. Plot `energy`, `dissipated` and `energy_balance` together (joules). Plot `tip_x` and `tip_z` as an XY curve. Telemetry is sampled at each physics step (5001 records in 10 s).

## Exercises

1. Compare damped vs undamped amplitudes and energy curves. Explain the loss of mechanical energy.
2. Verify the tip coordinates against trigonometric equations.
3. Change timestep, keeping duration fixed, and compare energy-balance drift. Record separate CSVs with OUTPUT. Restore the default before course validation.
4. Try different angles in the keyframe. The validator assumes 0.8 rad, original geometry and damping; update expectations when changing these.
5. Move on to `03_joint_control` and compare passive behavior with active PD/PID control.

The validator checks energy balance, initial condition, contacts, tip coordinates and expected qualitative motion. It does not validate real hardware.
