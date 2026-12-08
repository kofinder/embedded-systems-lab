<!-- Phase 14 | Folder: 14_image_segmentation | Model: image_segmentation.onnx -->

# ONNX Advanced Lab 14 — Image Segmentation

**WHAT → WHY → WHEN → WHERE → HOW → EXPERIMENT → VERIFY**

Prerequisites: Phase 12 Computer Vision, Phase 13 Object Detection; the shared
`onnx/common/` infrastructure, `robotics/.venvs/onnx/` Python environment and
ONNX Runtime C++ SDK. This lab is independent of the earlier lab source files.

## 1. WHAT — Image segmentation

Classification gives one set of class scores for an image. Detection returns
bounding boxes with class IDs and confidence scores. Semantic segmentation
assigns a category to each pixel; two instances of the same class need not be
separated. Instance segmentation returns a separate mask for every retained
object, even for objects of the same class. Panoptic segmentation combines
semantic and instance-level information. This lab implements instance segmentation.

A mask is a spatial tensor. Our exported binary mask is a UINT8 `[H,W]` array:
0 means background, 255 means foreground for this instance. Overlapping masks
are allowed. It is not a single mutually exclusive semantic class map.

## 2. WHY / WHEN / WHERE

Use masks when bounding rectangles include too much background: e.g., estimating
visible object area, inspecting shapes, selecting pixels for depth aggregation,
separating neighboring objects, and providing visual features to robot perception.
Mask boundaries are estimates, not guaranteed true object outlines. They are
not a safety-certified sensor or a grasp pose. A robot still needs calibration,
metric depth where appropriate, planning, collision checking and independent limits.

## 3. HOW — model and pipeline

```
BGR uint8 [H,W,3] → letterbox → RGB float32 [1,3,640,640]
                                      ↓
                                YOLOv8n-seg
                       ┌──────────────┴─────────────┐
                       ↓                            ↓
           [1,116,8400] candidates         [1,32,160,160] prototypes
                       ↓                            │
           confidence filter + box NMS              │
                       ↓                            │
           retained box + 32 coefficients ─────────┘
                       ↓
              weighted sum of prototypes
                       ↓
           bilinear sampling + box crop + threshold
                       ↓
           original-resolution binary masks + overlay + CSV
```

The official COCO YOLOv8n-seg checkpoint has 80 classes. The lab requests
fixed batch 1, fixed 640x640 input, CPU FP32, opset 17, no embedded NMS and no
optional graph simplification. The exporter-generated IR version is preserved.
The loader checks both output shapes and data types and resolves output names
by shape rather than relying on their order. Other YOLO versions, custom class
counts and different export settings can change this interface.

| Tensor | Shape | Elements | FP32 bytes |
|---|---|---:|---:|
| Image | `[1,3,640,640]` | 1,228,800 | 4,915,200 |
| Candidates | `[1,116,8400]` | 974,400 | 3,897,600 |
| Prototypes | `[1,32,160,160]` | 819,200 | 3,276,800 |

Both raw outputs total 7,174,400 bytes (~6.84 MiB), excluding intermediate
activations, copies and masks. A single 1280x720 UINT8 mask costs 921,600 bytes
uncompressed. Saving a full-resolution mask per object can be expensive; this
lab processes one at a time, writes PNGs, and caps results at 300 detections.

## 4. Preprocessing — reuse Phase 13

1. Decode a BGR UINT8 image (ignore EXIF orientation in both implementations).
2. Compute `r = min(640/W, 640/H)` and round resized dimensions to nearest
   integer (half-up), with minimum one pixel.
3. Resize RGB with OpenCV `INTER_LINEAR_EXACT` and pad using value 114.
   Odd padding is split with the extra pixel on the right/bottom.
4. Divide by 255; transpose HWC → CHW; add batch dimension; make contiguous FP32.
5. Save exact resized ratios `sx = nw/W`, `sy = nh/H` and left/top padding.

Example: 1280x720 becomes 640x360 with 140 rows of top and bottom padding.
The transform preserves aspect ratio up to rounding. Do not apply MobileNet's
mean/std normalization, center crop, or another sigmoid to YOLO class scores.
Our OpenCV interpolation/rounding convention is shared between languages; it
may differ from the official predictor at individual pixels.

## 5. Decode candidates

For candidate `j`, `raw[0, :, j]` contains:

| Channels | Meaning |
|---|---|
| 0–3 | Center x, center y, width, height in model-input pixels |
| 4–83 | 80 activated class confidence scores |
| 84–115 | 32 signed mask coefficients |

116 = 4 + 80 + 32. 8400 = 80² + 40² + 20². This is not the number of detected
objects. There is no separate objectness channel in this export. Do not clamp
mask coefficients to [0,1]; they are not probabilities.

Select the best class per candidate, retain scores >= 0.25, convert XYWH to XYXY,
reject invalid boxes, and perform class-aware greedy bounding-box NMS with IoU
> 0.45. Sort by score descending, then candidate index ascending for ties.
Preserve the candidate index: it is how we find the correct mask coefficients
later. Reverse letterbox with `(x-left)/sx`, `(y-top)/sy`, clip to the original
image rectangle, and discard degenerate results. This is single-label-per-box
NMS, not mask NMS or a multi-label detection implementation.

## 6. Mask prototypes and coefficients

The 32 prototypes are shared spatial feature maps, NOT 32 objects or 32 class
masks. For each retained detection, combine its own signed coefficients with
those maps. At spatial location (u,v):

```
L(u,v) = sum(k=0..31) coeff[k] * proto[k,u,v]
probability = sigmoid(L) = 1/(1+exp(-L))
```

For a toy two-prototype example:

```
P0 = [[ 1,-1], [ 1,-1]]
P1 = [[-1,-1], [ 1, 1]]
c  = [2, 1]
L  = [[ 1,-3], [ 3,-1]]
M  = [[ 1, 0], [ 1, 0]]   # sigmoid(L) > .5
```

Different coefficients produce different masks from the same prototypes.
The equivalent matrix multiplication is `[D,32] @ [32,25600] → [D,25600]`,
where D is the retained instance count. Our implementation reconstructs one
instance at a time using float64 accumulation to reduce cross-language error.
The mask is not a class-confidence score. The 0.5 mask threshold is separate
from the 0.25 detection confidence and 0.45 NMS threshold.

## 7. Spatial reconstruction (explicit lab convention)

Each original pixel center `(x+0.5,y+0.5)` maps into the letterboxed input as
`((x+0.5)*sx+left, (y+0.5)*sy+top)`. Map this to the prototype's pixel-center
coordinate system:

```
px = ((x+0.5)*sx + left)*160/640 - 0.5
py = ((y+0.5)*sy + top )*160/640 - 0.5
```

Clamp to [0,159], bilinearly interpolate the four neighboring logits, and retain
foreground if the interpolated logit is strictly greater than zero AND the
original pixel center lies in the half-open box `[x1,x2) × [y1,y2)`.
This is mathematically equivalent to thresholding sigmoid at > 0.5, without
computing exp. A zero logit is background. Interpolate before thresholding;
resizing a thresholded mask instead would produce different edges.

Example for 1280x720: prototype x for original pixel x=0 is
`(0.5*0.5)*0.25-0.5 = -0.4375`, clamped to 0. For y=0 it is
`(0.5*0.5+140)*0.25-0.5 = 34.5625`. Padding is thus accounted for.

Our direct bilinear sampling and original-coordinate crop are deliberate
educational choices. They avoid multiple intermediate resize buffers and are
not promised to match every Ultralytics `process_mask`/`process_mask_native`
implementation pixel-for-pixel (crop order, rounding, interpolation can differ).
Mask quality is constrained by the low-resolution prototypes and source model.

## 8. Project architecture

```
14_image_segmentation/
  Makefile             # delegates to ../common/project.mk
  CMakeLists.txt       # shared native build + OpenCV + independent C++ test
  requirements.txt
  README.md
  data/sample.png      # same public-domain photo as Phase 13
  data/README.md
  model/.gitkeep
  src/create_model.py  # pretrained PyTorch → ONNX + reference artifacts
  src/inspect_model.py # ModelProto, ports, graph and initializer counts
  src/pipeline.py      # pure NumPy/OpenCV application logic
  src/inference.py     # ORT Python execution
  src/postprocess.hpp  # C++ standard-library decode/NMS/mask logic
  src/main.cpp         # ORT/OpenCV C++ application
  src/test_pipeline.py # eight independent Python tests
  src/test_postprocess.cpp
  src/compare_results.py # optional actual mask parity gate
```

## 9. Setup and run

Extract this archive inside your existing `robotics/onnx/` directory, not inside
`common/`. Back up any files you already modified. The shared scripts are not
duplicated or changed. Native SDK location defaults to
`robotics/third_party/onnxruntime/`; set `ONNXRUNTIME_ROOT` if needed.

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx
unzip ~/Downloads/onnx_image_segmentation_project.zip
cd 14_image_segmentation
# If missing, Ubuntu/Debian native headers and libs:
sudo apt install libopencv-dev
# If matching CPU torch/torchvision are not already installed:
../../.venvs/onnx/bin/python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
```

`make setup` installs common and local dependencies into the existing ONNX
virtual environment. Reuse Phase 13's `opencv-python`; do not install both
`opencv-python` and `opencv-python-headless` into one environment. If headless
is present, uninstall it before setup and ensure the GUI wheel is installed.
`make generate` needs internet on first use to obtain `yolov8n-seg.pt`. No model
weights are bundled, and no random weights are silently substituted. The
Ultralytics API is version-dependent; if output validation fails, inspect the
actual version and outputs instead of relabeling shapes. Export is CPU-only.

Run both implementations, then compare masks:

```bash
make run
../../.venvs/onnx/bin/python src/compare_results.py
SEGMENTATION_IMAGE=/absolute/path/to/photo.jpg make run
```

Custom images are processed after the sample reference verification. No
regeneration is needed for another image. The program does not connect a live
camera or command a robot. `make clean` removes model/build artifacts, including
checkpoints and results, so archive anything you want to retain before cleaning.

## 10. Verification, outputs and timing

During generation, the raw eager PyTorch outputs for the preprocessed sample
are recorded. The exported model is structurally checked, then ORT Python
predictions and prototypes are compared to PyTorch. The runtime applications
repeat that check, plus preprocessing parity, on each sample run.

- Input: abs tolerance 1e-7, relative 0.
- Box predictions: abs 0.05 model pixels, relative 1e-3.
- Scores, mask coefficients and prototypes: abs 2e-3, relative 1e-3.
- `compare_results.py`: identical sample candidate sets and classes, score
  difference <= .002, original box coordinates <= 1 px, mask IoU >= .98.
  Empty reference detection sets fail rather than vacuously passing.
  Candidate matching is deliberately strict; near ties or thresholds can
  change retained IDs even if masks are otherwise similar. Investigate such
  discrepancies rather than assuming an inference failure or raising tolerance.

`build/segmentation_artifacts/` contains the downloaded checkpoint, exported
model, `labels.txt`, little-endian `reference_input.f32`, `reference_raw.f32`,
`reference_proto.f32`, and result sets named `pytorch_sample`, `python_sample`,
`cpp_sample` (plus optional custom results). Each result has an overlay PNG,
CSV with candidate/class/score/box/mask pixel count and filename, and a
`*_masks/` directory with binary PNGs. Runtime results also save raw tensors.
Overlays use class-based colors; instances remain distinct in their separate
mask files. Generated sample masks use our explicit postprocessing convention,
not official predictor masks. Binary outputs are little-endian FP32; the C++
application rejects big-endian hosts. View with ordinary image tools or Netron
for the model graph.

Timing: 3 warmup and 10 measured inference runs per image, P50/P95, plus single
preprocessing and decode/NMS measurements. Mask reconstruction + overlay +
disk output is a combined separate measurement; it is not pure kernel time.
C++ preprocessing includes image decode; Python excludes decode. Do not compare
these preprocessing numbers as an identical benchmark. Ten timings are only
illustrative. This is not a hard real-time benchmark.

### Run without pretrained weights or runtime

```bash
../../.venvs/onnx/bin/python src/test_pipeline.py
g++ -std=c++17 -Wall -Wextra -pedantic src/test_postprocess.cpp -o /tmp/segmentation_test
/tmp/segmentation_test
```

Both test a synthetic 8x4 image where two retained instances have complementary
left/right masks, and a lower-scoring duplicate is suppressed. A crop of
`[2,1,6,3]` has exactly eight foreground pixels with uniformly positive logits.
Tests also exercise invalid arrays and zero/negative logits. Python checks
real-image preprocessing and signed coefficients. CTest includes the standalone
native test as well as actual inference when the SDK is installed.

## 11. Fifteen practical experiments

| # | Action | Expected learning |
|---|---|---|
| 1 | Run independent tests | Separate postprocessing from inference |
| 2 | Run make inspect | Identify the two output tensors |
| 3 | Compute FP32 bytes manually | Understand memory overhead |
| 4 | Compare Phase 13 and 14 image input | Same model-family preprocessing |
| 5 | Print raw[0,:,j] for one kept candidate | Separate scores from coefficients |
| 6 | Set all coefficients of a synthetic candidate to zero | Empty mask |
| 7 | Reverse the sign of toy coefficients | Complementary foreground away from zero ties |
| 8 | Calculate a 2x2 prototype mixture manually | Understand weighted sums |
| 9 | Print exact sx, sy and padding on a wide image | Undo letterbox geometry |
| 10 | Crop a positive toy mask to a smaller box | Only box-interior centers remain |
| 11 | Change confidence threshold in both decode functions | Change retained candidates |
| 12 | Change NMS threshold in both implementations | Change overlap suppression |
| 13 | Compare actual masks via compare_results.py | Verify mask IoU and candidate parity |
| 14 | Run with a portrait and landscape photo | Observe original-sized mask outputs |
| 15 | Measure inference vs mask+render+I/O time | Identify processing bottlenecks |

Use temporary copies for experiments, restore baseline settings before running
parity tests. Do not change model weights or file metadata to force a result.
For a new threshold, modify the comparison policy and regenerate all matching
reference artifacts explicitly. A raw parity check does not prove segmentation
accuracy; compare predictions to labeled ground truth for that purpose.

## 12. Knowledge questions and answers

1. What distinguishes instance from semantic segmentation? Instance masks
   separate individual objects; semantic maps label classes per pixel.
2. Why 116 channels? Four box coordinates + 80 class scores + 32 coefficients.
3. Are 32 prototypes 32 objects? No, they are shared feature maps.
4. Are coefficients probabilities? No; they can be negative or large.
5. Why preserve candidate index after NMS? To retrieve matching coefficients.
6. What is the shape of a prototype logit map? `[160,160]` per detection.
7. Why is `logit > 0` equivalent to `sigmoid(logit) > .5`? Sigmoid is strictly
   increasing and sigmoid(0)=.5.
8. Why undo padding? Otherwise mask and box positions do not align with source pixels.
9. Is box IoU the same as mask IoU? No; the latter compares foreground pixels.
10. Can this mask alone command a robot grasp? No; depth, calibration, planning,
    validation and independent safety constraints are needed.

## 13. Mastery checklist

- [ ] Explain all three vision tasks and their outputs.
- [ ] Explain the two raw YOLO outputs and 32 signed coefficients.
- [ ] Calculate a toy mask and memory footprint independently.
- [ ] Explain letterbox reversal, bilinear interpolation, crop and threshold.
- [ ] Run independent tests, generate, inspect, execute Python and C++.
- [ ] Compare real outputs and investigate any parity failures.
- [ ] Understand model and postprocessing limitations for robotics.

## 14. Verification status and references

Packaging tests: eight Python tests, C++17 standalone test, Python syntax,
shared Make command dry runs and ZIP integrity. Actual pretrained inference,
export and native runtime compilation are pending: Ultralytics, ONNX, ORT and
native OpenCV/ORT development libraries are unavailable in the packaging
container. No pretrained results or performance figures are claimed.

Official documentation:
- https://docs.ultralytics.com/models/yolov8/
- https://docs.ultralytics.com/tasks/segment/
- https://docs.ultralytics.com/reference/utils/ops/
- https://docs.ultralytics.com/integrations/onnx/
- https://onnxruntime.ai/docs/
- https://www.ultralytics.com/license — review AGPL-3.0/Enterprise terms before proprietary or commercial deployment.

Next: Phase 15 — Depth Estimation, relative versus metric depth and camera geometry.
