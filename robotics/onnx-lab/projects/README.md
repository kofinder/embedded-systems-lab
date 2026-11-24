# ONNX Robotics Course — 13 hands-on projects

Target: Ubuntu 24.04 x86_64, Python 3.12, C++17, CMake 3.28, ONNX 1.23.2 and native/Python ONNX Runtime 1.32.0, matching the supplied terminal output. Uses the existing robotics workspace, and never installs over the CPU ONNX Runtime or Isaac Lab.

## 1. Extract and start

```bash
export ROBOT_WS="$HOME/workspaces/embedded-systems-lab/robotics"
mkdir -p "$ROBOT_WS/onnx-lab"
# Change the archive location if your browser saved elsewhere.
unzip -n ~/Downloads/onnx-robotics-course.zip -d "$ROBOT_WS/onnx-lab"
cd "$ROBOT_WS/onnx-lab/onnx-robotics-course"
source env.sh
./check_environment.sh
code .
cd 01-linear-model
./run.sh
```

`unzip -n` avoids overwriting existing files. Each numbered folder has complete local source, its own README and executable run.sh; run from that folder (`bash run.sh` also works if executable bits are lost). Models are generated locally by the scripts, rather than shipped as opaque binaries. Build directories are generated locally. No internet is needed for base labs once the existing Python and native dependencies are installed. Paths are overrideable with `ROBOT_WS`, `ONNXRUNTIME_ROOT`, `ONNX_PYTHON`. Do not run scripts with sudo. If you have globally exported `LD_LIBRARY_PATH` for another ORT distribution, remove its conflicting entry for the session; CMake embeds the local native path for these examples.

## 2. Course map

| Project | Topic | Default execution | Extra requirements |
|---|---|---|---|
| 01-linear-model | Computational graph, Python/C++ inference | CPU | None |
| 02-tensors-memory | Dynamic batch, memory ownership, types | CPU | None |
| 03-operators-inspection | MatMul, Add, ReLU, model inspection | CPU | None |
| 04-neural-network-cpp | Train XOR with C++, export weights | CPU | None |
| 05-pytorch-export | Train and export PyTorch model | CPU | Separate training venv |
| 06-runtime-advanced | I/O binding, profiling | CPU | None |
| 07-camera-object-detection | OpenCV, detection decoder, NMS | Synthetic fixture | libopencv-dev; optional YOLO weights/webcam |
| 08-cuda-benchmark | CPU benchmark / optional CUDA | CPU | NVIDIA GPU and compatible native EP for CUDA |
| 09-rl-policy | Train tabular Q-learning agent; C++ policy | CPU | None |
| 10-mujoco-integration | Native MuJoCo control loop | Headless | Existing MuJoCo venv / native library |
| 11-isaaclab-deployment | Offline policy parity + real export workflow | Synthetic fixture | Isaac Lab / checkpoint for real policy |
| 12-ros2-inference | ROS 2 Jazzy C++ subscriber/publisher | ROS topics | ROS 2 Jazzy and colcon |
| 13-stm32-deployment | Host inference and safe UART LED command | Dry-run | STM32 / PlatformIO / UART for bench test |

Every README contains exact run commands, expected outputs, what the example teaches, and requirements. For the hardware projects, the synthetic and dry-run modes are intentional; they are not substitutes for real robot validation. No pretrained YOLO or Isaac Lab checkpoint or proprietary SDK is bundled.

## 3. Base requirements if anything is missing

```bash
sudo apt update
sudo apt install -y build-essential cmake ninja-build gdb unzip python3-venv
# Only if your existing ONNX environment is missing:
python3 -m venv "$ROBOT_WS/.venvs/onnx"
"$ONNX_PYTHON" -m pip install onnx onnxruntime numpy
```
Native ORT headers and .so files must already be at `$ONNXRUNTIME_ROOT`. Official releases: https://github.com/microsoft/onnxruntime/releases. For the advanced projects read their README before installing optional dependencies. Training dependencies are not installed automatically.

## 4. Run core sequence

From this root:
```bash
./run_core.sh
```
Runs projects 01, 02, 03, 04, 06, 08 (CPU), 09, 11 (fixture), and 13 (dry-run), stopping on the first failure. Does not access physical hardware, ROS, a camera, GPU or Isaac Sim. Run projects 05, 07, 10, 12 separately after setup. For C++ debug builds, use `gdb --args ./build/<program> <model-path>`; inspect source and input buffers after initialization. All paths in commands are relative to the numbered folder unless noted.

## 5. Troubleshooting

- `No module named onnx`: check `$ONNX_PYTHON` points to the installed ONNX virtual environment.
- Header or library not found: `ls "$ONNXRUNTIME_ROOT/include" "$ONNXRUNTIME_ROOT/lib"`. Use the native archive, not the Python wheel.
- Unexpected native runtime version: `ldd build/<program>` and inspect `LD_LIBRARY_PATH`; do not mix versions. When changing roots, use a fresh build directory.
- `Permission denied`: run `bash run.sh`; serial device permissions are described in Project 13.
- `CUDA` error: CPU lessons remain valid; read Project 08, do not silently fall back.
- A generated model validation failure should stop the script. Read the traceback; do not skip checks.

## 6. Validation status

See `VALIDATION.md` for what was actually checked when packaging. Expected outputs are acceptance criteria, not claims that every external runtime or target was tested. Your exact installation is the target environment. Start with Project 01 and progress individually.

Original educational source code in this bundle is available under the MIT license (see LICENSE). Third-party dependencies have their own terms. Official reference links are in each README.
