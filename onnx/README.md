# ONNX learning workspace — 22 phases

Start here. Place this directory directly under `robotics/`. Each numbered directory is a separate lab; `common/` is shared infrastructure.

## Study roadmap

| Phase | Lesson (open README first) | Primary ONNX model |
|---|---|---|
| 01 | [Tensor](01_tensor/README.md) | Included |
| 02 | [Operator](02_operator/README.md) | Included |
| 03 | [Node](03_node/README.md) | Included |
| 04 | [Attribute](04_attribute/README.md) | Included |
| 05 | [Io](05_io/README.md) | Included |
| 06 | [Initializer](06_initializer/README.md) | Included |
| 07 | [Graph](07_graph/README.md) | Included |
| 08 | [Model](08_model/README.md) | Included |
| 09 | [Runtime](09_runtime/README.md) | Included |
| 10 | [Conversion](10_conversion/README.md) | Included |
| 11 | [Integrations](11_integrations/README.md) | Included |
| 12 | [Computer Vision](12_computer_vision/README.md) | Generate locally |
| 13 | [Object Detection](13_object_detection/README.md) | Generate locally |
| 14 | [Image Segmentation](14_image_segmentation/README.md) | Generate locally |
| 15 | [Depth Estimation](15_depth_estimation/README.md) | Generate locally |
| 16 | [Quantization](16_quantization/README.md) | Generate locally |
| 17 | [Hardware Acceleration](17_hardware_acceleration/README.md) | Generate locally |
| 18 | [Ros2 Integration](18_ros2_integration/README.md) | Generate locally |
| 19 | [Mujoco Simulation](19_mujoco_simulation/README.md) | Generate locally |
| 20 | [Vlm Integration](20_vlm_integration/README.md) | Generate locally |
| 21 | [Vla Integration](21_vla_integration/README.md) | Generate locally |
| 22 | [Intelligent Robot](22_intelligent_robot/README.md) | Generate locally |

## Learning sequence

- 01–08: representation, tensors, operators and graphs.
- 09–11: runtime, conversion and integration.
- 12–15: visual perception.
- 16–17: optimization and acceleration.
- 18–19: ROS 2 and simulation.
- 20–22: multimodal policies and capstone.

## Start a lesson

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx/01_tensor
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
```

Study the local README, then `src/create_model.py`, `src/inspect_model.py`, `src/inference.py`, and `src/main.cpp`. Additional tests and comparisons are documented per lesson. `make test` runs CTest after native compilation, not every Python test.

## Naming contract

Folder: `NN_topic`; project/model: `topic`; model: `model/topic.onnx`; executable: `build/topic_demo`. Consistent source entrypoint names are intentional and used by shared scripts. Do not prefix model or executable names. `common/` is not a lesson.

## Environment

Use `robotics/.venvs/onnx/bin/python` and `robotics/third_party/onnxruntime/`, or override `ONNX_PYTHON` and `ONNXRUNTIME_ROOT` with absolute paths. Create the venv if missing. Extra requirements are in each lesson's `requirements.txt`. Vision labs require matching PyTorch/vision packages and native OpenCV where documented; use only one OpenCV Python wheel per environment. GPU, ROS 2 and MuJoCo need compatible dependencies; see phases 17–19. Do not install CPU and GPU ONNX Runtime wheels together. Pretrained downloads occur during model generation for applicable vision labs.

## Migration

Back up the old `onnx/` folder outside the workspace before extracting this archive; do not overlay it. Machine-specific build directories and Python caches were removed. Existing ONNX files and verification artifacts are preserved, but regenerate model/fixture pairs with `make generate` before use. `make clean` removes build/, the primary model and src Python caches; secondary models may remain. See [AUDIT.md](AUDIT.md).
