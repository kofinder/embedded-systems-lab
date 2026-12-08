# RoboPick workcell (v0.3.0)

Source: `assets/scenes/workcell.xml`. Generated runtime model: `assets/generated/franka_emika_panda/robopick_scene.xml` (not committed). `make generate` copies shared assets only once, then regenerates the composed model each time. It never edits the shared Panda model or project-local upstream snapshot.

Coordinates in metres, world frame: x forward from the base, y lateral, z up. Tabletop is z=0. Robot uses the upstream home pose. Cube initial centers: red (0.48, 0.12, 0.023), green (0.60, 0.02, 0.023), blue (0.61, 0.23, 0.023). Cube half-edge 0.022, mass 0.06 kg. Target center (0.48, -0.24), half-width 0.095; target marker has collisions disabled. Camera `overview_rgb` uses a fixed oblique view and 48-degree vertical field of view. Physics timestep 0.002 seconds.

Panda qpos addresses 0–8 remain unchanged; red, green, blue free-joint qpos addresses 9, 16, 23 respectively. A free joint uses xyz and quaternion wxyz. The home keyframe is extended with the cube positions and identity quaternions; if the upstream Panda layout changes, generation refuses unexpected key dimensions. The native and Python tests verify the actual compiled scene contract.

The task is not yet controlled: no scripted manipulation, kinematics, ROS 2, ONNX, VLM or VLA. Reachability, camera visibility, and collision behavior must be checked in the actual simulator before training. The next increment implements robot state and command interfaces, then FK/IK and control.
