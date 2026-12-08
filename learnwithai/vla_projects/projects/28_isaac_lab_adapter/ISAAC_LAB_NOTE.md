# Connecting the adapter to a real Isaac Lab task

`./run.sh 28` performs **dry-run output only**. It does not import Isaac Lab,
create a simulation or call actuator APIs. To turn it into real simulation:

1. Open the Isaac Lab release you installed (`third_party/IsaacLab`).
2. Choose a supported robot articulation and an environment with action terms.
3. Resolve the robot's real joint names and limits; **do not assume shoulder/elbow/wrist order**.
4. Map validated target values into the configured joint-position action term, or
   the corresponding actuator target interface for your installed Isaac Lab version.
5. Step the environment and compare realized joint positions against requested ones.
6. Keep emergency-stop, position, rate and torque limits separate from the AI policy.

Official reference: https://docs.nvidia.com/isaaclab/3.0/concepts/controllers
