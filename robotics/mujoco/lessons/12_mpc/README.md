# 12 — MPC: finite-horizon predictive control
A 1 kg frictionless horizontal slider (no contact, no damping) uses bounded forces {-4,-2,0,2,4} N. At each 50 ms control update enumerate 5^5 candidate force sequences over a five-step horizon (0.25 s), predict with the same semi-implicit update as the model, score tracking, speed, effort and terminal error, then apply only the first action for 10 physics steps. Replan from measured state. This is genuine discrete-input receding-horizon MPC, not a continuous QP solver. Plot position/target, velocity, force and predicted_cost. Verify |force|<=4 N and final tracking; quantized force can leave residual error. Change weights or horizon (computational cost grows exponentially). A mismatched mass is a useful model-robustness experiment.

## Run
```bash
make studio  # independent MJCF viewer; close to return to terminal
make record
make plot
make analyze
```
`make analyze` checks CSV integrity and any stated profile-specific checks; it is not proof of physical validity. All angles are radians, distances meters, time seconds. Use the supplied XML and gains for the stated reference checks.
