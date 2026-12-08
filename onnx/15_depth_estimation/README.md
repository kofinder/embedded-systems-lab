<!-- Phase 15 | Folder: 15_depth_estimation | Model: depth_estimation.onnx -->

# Phase 15 — ONNX Depth Estimation

## WHAT / WHY / WHEN / WHERE / HOW

WHAT: estimate relative scene depth from a single RGB image. WHY: understand spatial ordering beyond detection and segmentation. WHEN: visual perception, offline experiments and scene understanding. WHERE: camera applications, embedded AI and robotics. HOW: decode, resize, normalize, infer, validate, visualize. A separate metric geometry exercise explains calibrated projection. This is not a safety-rated ranging system.

## Architecture

```
BGR image -> RGB -> 518x518 cubic resize -> FP32 NCHW normalization
          -> Depth Anything V2 Small -> relative depth [1,518,518]
          -> resize to source dimensions -> min/max -> TURBO PNG
```

The pretrained Hugging Face checkpoint is `depth-anything/Depth-Anything-V2-Small-hf`, loaded through Transformers. DINOv2 visual features are decoded into a dense depth map. The fixed square input (37 x 37 patches of size 14) intentionally distorts nonsquare images; it is an educational cross-language convention, not the official aspect-preserving preprocessing. Both languages and the PyTorch reference use the same input. Official implementation: https://github.com/DepthAnything/Depth-Anything-V2 ; model card: https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf . Small model is Apache-2.0. No weights are bundled. The exporter uses eager attention and the legacy TorchScript-based exporter (dynamo=False), opset 18, for a fixed-shape tracing exercise; this path is deprecated in modern PyTorch and export compatibility is not guaranteed. Preserve the exporter-generated IR version. The code fails explicitly if shape or numerical parity is wrong.

## Setup / run

Extract `15_depth_estimation/` into `~/workspaces/embedded-systems-lab/robotics/onnx/` beside `common/`. Back up existing edits. On Ubuntu install `sudo apt install libopencv-dev`. Reuse your CPU PyTorch installation in `robotics/.venvs/onnx`; otherwise install with `../../.venvs/onnx/bin/python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu`. Install only one OpenCV Python distribution; this lab expects opencv-python, as in Phase 13/14. The requirements use Transformers 4.x and PyTorch >=2.6; exact compatible versions may need local adjustment. Internet is needed for the first model download. Native SDK location is managed by common.

```bash
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
DEPTH_IMAGE=/absolute/path/to/photo.jpg make run
```

`make generate` writes `model/depth_estimation.onnx` and `build/depth_artifacts/reference_input.f32`, `pytorch_sample.f32`, `pytorch_sample.png`. Runs produce `python_sample.f32/png`, `cpp_sample.f32/png` and optional custom counterparts. Float files are little-endian row-major float32 (C++ assumes little-endian host). Do not delete references while retaining the model. Run generate again after clean. Each application runs the sample before a custom image. Two warmups plus five timed runs; median measures session.run API time, not acquisition or preprocessing. Native CTest also runs independent metric geometry test.

## Core concepts

Input shape [1,3,518,518] = 804,972 floats = 3,219,888 bytes. Output [1,518,518] = 268,324 floats = 1,073,296 bytes. These exclude parameters and activations. RGB channels use (pixel/255 - mean)/std, with mean [.485,.456,.406] and std [.229,.224,.225]. Transpose HWC to CHW, not reshape. Raw scores are relative inverse-depth-like: larger generally means nearer, not meters. Interpolate the float map before colorization. Map min to 0 and max to 255; constant maps use 0. TURBO colors are a visualization only; per-image min/max makes colors incomparable across scenes. Save raw values for quantitative comparisons. No accuracy claim follows from agreement between runtimes.

### Metric camera geometry (separate exercise)

Only with calibrated optical-axis metric depth Z, rectified pixel (u,v) and intrinsics fx,fy,cx,cy in pixels:

```
X=(u-cx)*Z/fx
Y=(v-cy)*Z/fy
Z=Z
```

Example u=420,v=290,fx=fy=500,cx=320,cy=240,Z=2 m -> (0.4,0.2,2) m in optical camera frame (right, down, forward). For robot coordinates, apply calibrated camera-to-robot rigid transform. If sensor provides radial range rather than optical-axis depth, convert first. Never feed raw relative predictions to project_metric. A single scale factor is not generally enough to recover metric depth; inverse depth may have unknown shift and scale. Use independently calibrated metric sensing or validated metric estimation, plus uncertainty and independent safety checks.

## Verify

```bash
../../.venvs/onnx/bin/python src/test_pipeline.py
g++ -std=c++17 -Wall -Wextra -pedantic src/test_geometry.cpp -o /tmp/depth_geometry_test
/tmp/depth_geometry_test
```

Sample input parity: atol=1e-5, rtol=1e-5; raw output parity against PyTorch: atol=.01, rtol=.002. OpenCV version differences can affect preprocessing; investigate discrepancies rather than blindly raising tolerance. Compare raw tensors, not colorized PNGs. Actual pretrained results, export and ORT/native build have not been verified in the packaging environment. Seven Python tests and standalone C++ geometry tests passed there.

## Experiments

1. Run independent tests before downloading weights.
2. Inspect the input shape, dtype and contiguous memory.
3. Verify one red pixel normalization manually.
4. Compare HWC and CHW indexing.
5. Inspect exported operator types and initializer count.
6. Compare PyTorch and ORT raw outputs.
7. Classify near/far ordering visually (not meters).
8. Test a portrait and landscape photograph; observe square-resize distortion.
9. Deliberately swap RGB/BGR and observe sample parity failure; restore.
10. Compare raw scores and normalized visualization.
11. Verify constant map handling.
12. Compare two different images with per-image min/max; explain why colors are not absolute.
13. Calculate metric projection for the center pixel and an off-center pixel.
14. Compare Python and C++ median session.run durations on your hardware.
15. Design a future RGB-D + segmentation pipeline with calibrated coordinate transforms.

## Knowledge questions (answers)

1. Is this model metric? No, relative.
2. Why 518? It is divisible by patch size 14.
3. Why RGB? Channel semantics must match training conventions.
4. Why transpose? Change axis order rather than merely reinterpret memory.
5. Why save raw floats? Colorization discards information.
6. Does min/max normalization recover meters? No.
7. Why validate finite values? Reject invalid model output.
8. What is Z in projection? Optical-axis metric depth, not radial range.
9. Does runtime parity imply accurate depth? No, only numerical agreement.
10. What is needed for robot-frame coordinates? Calibrated intrinsics and extrinsics, metric depth and safety validation.

Next phase: Quantization (FP32, FP16, INT8).

Direct cross-language check after both runs: `../../.venvs/onnx/bin/python src/compare_results.py` (atol=.02, rtol=.004).
