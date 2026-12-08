# hello_robot_stretch

Model: [hello_robot_stretch](https://github.com/google-deepmind/mujoco_menagerie/tree/main/hello_robot_stretch)  
Category: mobile_manipulators  
Reference lesson: [ 03_joint_control ](../../lessons/03_joint_control/README.md)

This is a model-aware starter, not a port of the reference lesson controller.
The original MJCF and assets are read in place from the shared Menagerie checkout.
Read its README and LICENSE before use or redistribution.

```bash
make menagerie-scenes
make model-path
make studio
make inspect
make record MODE=passive
make plot MODE=passive
make analyze MODE=passive
```

`make inspect` reports joint and actuator mappings, gains, biases and control limits.
Passive mode preserves model defaults (zero ctrl from reset, which can still command servos).
`MODE=keyframe` starts from keyframe 0 with its authored commands; no feedback policy is added.
A robot can fall or move unexpectedly. Neither mode is a locomotion, balancing, flight or grasp controller.
The generic validator checks finite numeric telemetry and timestamps only.
Implement a robot-specific controller in `src/main.cpp` after inspecting actuator semantics.
Use `MENAGERIE_SCENE=variant.xml` to select an upstream variant, or `MODEL=/absolute/path/scene.xml` for your own model.
See [Menagerie integration](../../docs/menagerie.md).
