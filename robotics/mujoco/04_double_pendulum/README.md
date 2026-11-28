# 04 — Double pendulum: coupled dynamics
Two serial hinge joints have coupled inertia and gravity. Neither is actuated; contact and damping are disabled on purpose to isolate conservative dynamics. RK4 is used for this experiment.

Equation: M(q) qdd + c(q,v) = 0. Inspect `qpos`, `qvel`, `mj_energyPos`, `mj_energyVel`, and `site_xpos`. Plot q1/q2, kinetic/potential energy and total energy. Total energy should remain nearly constant; the validator checks drift relative to the energy scale. Change initial elbow angle, mass or timestep, record separate files (`OUTPUT=...csv`), compare trajectories and energy drift. For larger initial angles sensitivity to initial conditions may become pronounced. No contact dynamics is tested here.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
