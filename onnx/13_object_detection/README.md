<!-- Phase 13 | Folder: 13_object_detection | Model: object_detection.onnx -->

# Phase 13 — ONNX Object Detection (YOLOv8n)

> Embedded Systems / Robotics Learning Lab. Build on Phase 12 (MobileNet image classification). Use the existing `onnx/common/` scripts and the shared Python environment. No copied scripts and no modifications to previous labs.

## 1. WHAT, WHY, WHEN, WHERE, HOW

- **WHAT:** Object detection estimates the location and category of objects in an image, with a confidence score for each detection.
- **WHY:** A robot needs spatial information as well as semantic information. Classification alone does not tell you where an object is.
- **WHEN:** Perception, visual inspection, navigation and manipulation research. Detection is not depth estimation, tracking, segmentation or a safety controller.
- **WHERE:** Camera frame -> application preprocessing -> ONNX Runtime -> application postprocessing -> annotated frame and detection records.
- **HOW:** Letterbox, BGR-to-RGB, HWC-to-NCHW, scale pixels, run the network, decode boxes, filter scores, apply class-aware NMS, undo padding and scale, clip coordinates, visualize.

## 2. Model and interface contract

We deliberately choose **YOLOv8n**, a small pretrained COCO model, rather than a newer end-to-end/NMS-free architecture. No training is required. Official checkpoint `yolov8n.pt` is downloaded by Ultralytics during generation, never substituted with random weights. Export uses a fixed shape, CPU, FP32, requested opset 17, `nms=False`, `simplify=False`, `dynamic=False`. Keep the generated IR version. This code is intentionally specific to the YOLOv8 raw layout, not a universal YOLO decoder.

| Property | Value |
|---|---|
| Input | `[1,3,640,640]`, FLOAT32, RGB, NCHW |
| Input scaling | Pixel / 255 (no ImageNet mean/std) |
| Output | `[1,84,8400]`, FLOAT32 |
| First four channels | center x, center y, width, height (input pixels) |
| Remaining 80 channels | Activated class confidence scores |
| Candidate count | 80×80 + 40×40 + 20×20 = 8400 |
| Confidence | >= 0.25 |
| IoU suppression | > 0.45, same class only |
| Maximum final detections | 300 |

The raw tensor is not 8400 final detections. The decoded coordinates are already in input pixels (no anchor/grid decoding needed). There is no separate objectness channel in this output. Do not multiply by imaginary objectness, apply a second sigmoid, or apply Softmax to these class scores. The lab selects the highest-scoring class per candidate, ties go to the lower class index. Other YOLO architectures/exports may use different layouts, score semantics or embedded NMS. Inspect and enforce the contract rather than blindly reshaping.

Input tensor: 1,228,800 floats = 4,915,200 bytes (4.6875 MiB). Raw output: 705,600 floats = 2,822,400 bytes (~2.69 MiB). This excludes model parameters and working memory.

```mermaid
flowchart TD
    A[Original BGR image] --> B[RGB + resize + letterbox 640x640]
    B --> C[Float32 NCHW / 255]
    C --> D[YOLOv8n ONNX Runtime]
    D --> E[Raw 1 x 84 x 8400]
    E --> F[Best class and confidence filtering]
    F --> G[xywh to xyxy + class-aware NMS]
    G --> H[Undo letterbox + clip]
    H --> I[CSV and original image with boxes]
```

## 3. Letterboxing and memory layout

Classification used center cropping and per-channel ImageNet normalization. Here cropping could discard objects, so we preserve the whole image and add padding.

For original width W and height H, `r = min(640/W,640/H)`. Resize to `nw=floor(W*r+0.5)`, `nh=floor(H*r+0.5)` (minimum 1 pixel). Center it using integer left/top padding, put any odd extra pixel on right/bottom. Fill with RGB `(114,114,114)`. The lab uses `INTER_LINEAR_EXACT` in both languages. This is a documented lab convention; differences in resize and rounding from the upstream predictor may produce slightly different detections. Keep actual resize factors `sx=nw/W`, `sy=nh/H` to reverse integer rounding accurately.

Example: 1280×720 -> 640×360, pad top/bottom 140 pixels. A point at (320,320) on the model canvas corresponds to (640,360) in the original image. Padding is not part of the original scene.

```python
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
# resize and pad to 640 x 640 as in pipeline.py
x = np.ascontiguousarray(canvas.transpose(2,0,1)[None], dtype=np.float32) / np.float32(255)
```

Memory offset for NCHW batch 1: `c*640*640 + y*640 + x`. C++ fills this exact order in a vector and wraps it in an `Ort::Value`; keep the vector alive for the inference call.

## 4. Read the detection tensor

The array is channel-major: `raw[0, c, j]`, where j is candidate index. C++ flat indexing: `raw[c*8400+j]`. A transpose to `[8400,84]` in NumPy is legitimate but reshape alone does not rearrange memory.

Imagine candidate j contains `(cx,cy,w,h)=(320,320,160,100)` and class scores `person=.85`, `bicycle=.14`, etc. Best class is person, score .85. Convert to corners:

```
x1 = cx - w/2 = 240
x2 = cx + w/2 = 400
y1 = cy - h/2 = 270
y2 = cy + h/2 = 370
```

For the 1280×720 example: `(480,260,800,460)` after subtracting the 140px top padding and dividing by 0.5. Clip to `[0,W]` and `[0,H]` (continuous box geometry); raster drawing separately clips to W-1/H-1. Reject degenerate boxes and boxes entirely in padding.

## 5. Intersection over Union (IoU)

IoU = intersection area / union area. For A=(0,0,100,100) and B=(20,20,120,120): intersection=80×80=6400; union=10000+10000-6400=13600; IoU=0.470588. With threshold .45, these overlapping boxes trigger suppression if they predict the same class. Identical nondegenerate boxes have IoU 1, disjoint boxes IoU 0. IoU here uses continuous coordinate geometry, not inclusive integer pixels.

## 6. Non-Maximum Suppression (NMS)

1. Filter candidates below the confidence threshold; reject nonpositive widths/heights.
2. Sort descending by score, breaking ties by original candidate index.
3. Keep the highest-scoring remaining box. Suppress lower-ranked boxes of the **same class** if IoU exceeds the threshold. Repeat.
4. Remap surviving boxes to original image, clip and discard empty boxes. Stop after 300 valid detections.

| Candidate | Class | Score | Box | Result |
|---|---|---:|---|---|
| A | person | .90 | [0,0,100,100] | Keep |
| B | person | .80 | [20,20,120,120] | Suppress (IoU .47) |
| C | bicycle | .70 | [0,0,100,100] | Keep (different class) |
| D | person | .20 | [200,200,250,250] | Filter by confidence |

NMS is greedy; it is not a global optimization and can suppress real overlapping objects. Class-aware NMS does not suppress different classes. Raising confidence reduces candidates; lowering IoU threshold makes suppression stronger. Neither setting guarantees correctness. A score is not a calibrated probability of correct detection.

## 7. Architecture and installation

```text
robotics/onnx/
  common/                 # unchanged
  13_object_detection/
    Makefile
    CMakeLists.txt
    requirements.txt
    README.md
    data/sample.png       # included real photograph, see provenance
    model/.gitkeep
    src/create_model.py   # pretrained checkpoint, eager reference, export
    src/inspect_model.py  # graph and IO inspection
    src/pipeline.py       # preprocessing, IoU, NMS, remapping, annotations
    src/inference.py      # Python ORT and benchmark
    src/main.cpp          # OpenCV and native ORT
    src/postprocess.hpp   # C++ decoding and NMS, independent of ORT/OpenCV
    src/test_pipeline.py
    src/test_postprocess.cpp
```

Extract the ZIP in `robotics/onnx/` (not `robotics/`); back up an existing object_detection lab first. Requires common infrastructure from the earlier shared workspace. Ubuntu/Debian example:

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx/13_object_detection
sudo apt update
sudo apt install libopencv-dev
# If matching CPU torch and torchvision are not installed in this environment:
../../.venvs/onnx/bin/python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
# Ultralytics requires opencv-python. If Phase 12 installed opencv-python-headless,
# remove it before setup to avoid both distributions writing the cv2 namespace.
../../.venvs/onnx/bin/python -m pip uninstall -y opencv-python-headless
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
```

The OpenCV wheel change affects the shared ONNX environment; Phase 12 should work with `opencv-python` too. If you rerun Phase 12 setup and it reinstalls headless, resolve the conflicting wheels again. On a minimal Linux host `opencv-python` may also require `libgl1` / `libglib2.0-0` (package names vary). Use `pip check` to diagnose dependency conflicts. CPU-only torch/torchvision matching pair must support your Python version. Native SDK default is `robotics/third_party/onnxruntime`, override via `ONNXRUNTIME_ROOT=/path/to/sdk make build`. Optional `ONNX_PYTHON` overrides interpreter. Python package and C++ SDK versions need to support the exported IR/opset; do not edit model version numbers to bypass incompatibility.

First generation needs internet access (weights/dependencies); no pretrained model is bundled. Ultralytics is constrained to major version 8 but dependencies are not lockfile-pinned. Record `pip freeze` after successful local execution. The generator fails on unexpected IO or parity errors. If an export fails after an earlier successful generation, do not use old model/reference artifacts as new results; `make clean`, then generate again. Export may be sensitive to installed torch/ONNX versions. The model remains a single file for this small checkpoint.

Run both languages or a custom image:

```bash
make run
DETECTION_IMAGE=/absolute/path/photo.jpg make run
DETECTION_IMAGE=/absolute/path/photo.jpg make run MODE=python
```

Each run verifies the bundled sample before the optional custom image. The program never opens a GUI window. The sample is reused from Phase 12 to compare classification and detection; it is not a COCO validation dataset. Do not infer identities from detections. Optional: use a photograph of several everyday objects for a more informative multi-object example.

## 8. Inspect and verify

`make generate` loads official pretrained YOLOv8n, computes a reference on the exact lab input tensor using eager PyTorch, exports via Ultralytics, validates with ONNX checker, checks ORT port shapes/types and compares raw output. `make inspect` displays actual node counts, initializer counts, versions, names and operator histogram. Use Netron to see Conv, activation, concatenation, resizing and detection-head operations; exact topology depends on exporter version.

Python uses `session.run`; C++ uses `session.Run`. Both inspect actual port names (do not assume `images`/`output0`). Both verify raw output against the same PyTorch reference. Coordinate tolerance `atol=.05, rtol=.001`; class score tolerance `atol=.0002, rtol=.001`; input tolerance `atol=1e-7`. These are educational numerical checks, not accuracy guarantees. Detection lists can differ near confidence or NMS thresholds even if raw parity passes. Compare output CSVs using class, score and box IoU, not exact string equality. No claim of mAP accuracy without a labeled dataset. Reference files store little-endian FP32 in C order; C++ checks little-endian host and 4-byte floats.

```bash
../../.venvs/onnx/bin/python src/test_pipeline.py
# Independent C++ postprocessing test needs only the C++ standard library:
g++ -std=c++17 -Wall -Wextra -pedantic src/test_postprocess.cpp -o /tmp/detection_test
/tmp/detection_test
```

`make test` runs the native sample inference and standalone postprocessing tests after building. Pure tests use synthetic candidate data with known results and a real-image preprocessing test; they do not assert pretrained detection accuracy.

## 9. Generated artifacts

- `model/object_detection.onnx`: final deployment model.
- `build/detection_artifacts/`: downloaded checkpoint, export file (typically here), `labels.txt`, `reference_input.f32`, `reference_raw.f32`, `pytorch_sample.csv/png`.
- `python_sample.csv/png`, `cpp_sample.csv/png` plus corresponding `_raw.f32`; custom image analogues when requested.
- `build/object_detection_demo`: native executable.

CSV fields: candidate, class_id, score, x1, y1, x2, y2 (original image pixels). Both apps report preprocessing, median/P95 inference and postprocessing time. Inference benchmark uses 3 warm-ups and 10 measured runs, one CPU intra-op thread; timing excludes image decoding, session creation, annotation and disk I/O. Ten iterations are a quick exercise, not robust production benchmarking. `make clean` removes generated model, checkpoint, references and reports. Save results elsewhere first.

## 10. Experiments (restore baseline after each)

| # | Experiment | Verify |
|---|---|---|
| 1 | Run pure tests | All pass without ORT |
| 2 | Inspect shape in Netron | 1×3×640×640 to 1×84×8400 |
| 3 | Calculate tensor memory | Match section 2 |
| 4 | Try wide and tall images | Padding changes; aspect ratio retained |
| 5 | Examine a red pixel | RGB and scaling correct |
| 6 | Omit BGR conversion | Sample input parity fails |
| 7 | Incorrectly reshape HWC to CHW | Sample input parity fails |
| 8 | Decode a synthetic candidate manually | Correct xyxy |
| 9 | Calculate IoU by hand | 6400/13600 |
| 10 | Set confidence to .50 in both languages | Fewer/equal initial candidates |
| 11 | Lower IoU threshold | More aggressive greedy suppression; count need not be strictly monotonic |
| 12 | Remove same-class restriction | Observe cross-class suppression |
| 13 | Compare Python and C++ outputs | Raw parity and visually similar boxes |
| 14 | Compare original and letterbox coordinates | Correct remapping |
| 15 | Benchmark with more warm-ups and repetitions | Understand latency variation |

## 11. Knowledge check (answers below)

1. How does classification differ from detection?
2. Why letterbox instead of center crop?
3. Why 84 channels?
4. Does this output have an objectness channel?
5. What does 8400 mean?
6. What is the memory offset for candidate j, channel c?
7. Convert (cx=10,cy=20,w=8,h=6) to corners.
8. What is IoU for two identical nondegenerate boxes?
9. Why can two different-class boxes survive NMS despite overlap?
10. Why do pixel coordinates not directly provide robot motion commands?

Answers: (1) detection includes location and multiple instances; (2) preserve entire scene; (3) four coordinates plus 80 scores; (4) no; (5) candidate locations across feature scales; (6) c×8400+j; (7) [6,17,14,23]; (8) 1; (9) class-aware suppression; (10) depth, calibration, coordinate transforms, planning and independent safety constraints are required.

## 12. Robotics connection and mastery

A detection can inform a perception pipeline, not command a robot directly. Image coordinates are 2D, not metric 3D positions. For grasping or navigation, use calibrated camera intrinsics/extrinsics, depth or another localization method, timestamps, tracking, motion planning and independent collision/actuator safety systems. An ordinary COCO detector can miss unseen objects and is not a safety-certified detector.

- [ ] Explain letterbox geometry, NCHW and scaling.
- [ ] Read the raw YOLO tensor and distinguish it from final detections.
- [ ] Compute IoU and class-aware NMS manually.
- [ ] Run Python and C++ applications on the same sample and my own image.
- [ ] Inspect logs and verify model output parity.
- [ ] Explain detection limitations and the path from 2D perception to robotic action.

Next: Phase 14 — Image Segmentation (pixel masks, rather than only rectangular boxes).

## 13. Sources and licensing

- Ultralytics ONNX export: https://docs.ultralytics.com/integrations/onnx/
- Raw output layouts: https://docs.ultralytics.com/guides/end2end-detection/
- YOLOv8: https://docs.ultralytics.com/models/yolov8/
- Licensing: https://www.ultralytics.com/license — review AGPL-3.0 and enterprise terms for Ultralytics software and models before redistribution or commercial/proprietary integration. This lab is intended for learning; it does not grant additional rights to model weights.
- ONNX Runtime: https://onnxruntime.ai/docs/
- Sample image source: `data/README.md`.

## 14. Verification performed during packaging

Six Python unit tests and independent C++17 postprocessing tests passed, including synthetic same-class suppression, cross-class retention, confidence filtering, remapping and NaN rejection. Python source compilation and shared Make command dry runs were checked. Actual pretrained checkpoint download, ONNX export/checker, inference, native OpenCV/ORT build, and CTest require local execution because the packaging environment lacks these dependencies. No measured pretrained detections or latency numbers are supplied.
