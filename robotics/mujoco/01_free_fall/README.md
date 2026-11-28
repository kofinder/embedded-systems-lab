# Lesson 01 — Free fall

**Goal:** understand MJCF, state, gravity, timestep and numerical verification before adding controllers.

```bash
make studio # close the GUI before continuing in this terminal
make build
make run
make record # results/simulation.csv
make plot
make analyze
```

A 0.1 kg sphere (radius 0.05 m) starts at height 1 m with zero velocity. Gravity is -9.81 m/s²; Euler timestep is 0.002 s. The program runs 1 second, with 501 samples including both endpoints. `mj_forward` updates derived data but does not advance time; `mj_step` advances physics. `xpos` contains the world body position; the free-joint velocity address +2 is vertical velocity.

## Theory and verification

Before contact, z(t) = 1 - 4.905 t² and vz(t) = -9.81 t. Ideal first floor contact is near 0.440 s when the center reaches 0.05 m. Actual contact timing and rebound depend on the integrator, timestep and contact model. Plot `height_m` with `ideal_height`, and `velocity_z` with `ideal_velocity`. Compare only before contact; ideal curves deliberately continue through the floor. The validator checks height, velocity and acceleration before 0.4 s and confirms contact occurs; it does not certify contact dynamics.

## Exercises

1. Comment out `sim.step()` and observe that simulation time stops advancing; restore it afterward.
2. Compare position at 0.2 and 0.4 s with the analytical equation.
3. Change timestep to 0.001 and 0.0005 and record each with `OUTPUT=dt_...csv`. Compare pre-contact height errors at matching times. Restore default afterward.
4. Change mass to 1 kg and compare pre-contact trajectories. Then change gravity and predict the effect. Default validation assumes supplied gravity and initial height.
5. Examine contact onset and rebound in Studio and PlotJuggler. Studio runs its own simulation independently of C++.

Next: `02_pendulum` — rotational dynamics.
