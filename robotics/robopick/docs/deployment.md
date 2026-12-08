# Deployment

Current deployment is the native MuJoCo executable `build/robopick`. Use `make run` for the viewer or `make run VIEWER=OFF RUN_ARGS='--headless --steps 1000'` for a headless simulation. CMake presets are optional and use a separate subdirectory under build/; override MUJOCO_ROOT if the installed SDK is not the default 3.3.7.

Future: train in Python, export ONNX with model metadata and preprocessing details, verify numerical parity against Python, run C++ inference, then connect ROS 2 packages through colcon. Do not deploy to real hardware without hardware-specific safety limits, validated controls, watchdog and emergency stop. The current project is simulation only.
