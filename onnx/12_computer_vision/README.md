<!-- Phase 12 | Folder: 12_computer_vision | Model: computer_vision.onnx -->

# Lesson 12 — ONNX Computer Vision (MobileNetV3-Small)

Advanced ONNX lab | Python + C++17 | CPU | OpenCV | PyTorch → ONNX → ONNX Runtime

## 1. Learning objectives (WHAT, WHY, WHEN, WHERE, HOW)

- **WHAT:** Image classification converts an image into scores for a predefined set of categories. It is not object detection, segmentation, face identification or a VLM.
- **WHY:** Real sensors provide pixels, not model-ready tensors. A reliable vision pipeline must preserve the model's input contract.
- **WHEN:** After acquiring a camera frame or image file, before application decisions.
- **WHERE:** Embedded perception, robotics, edge AI and inspection applications.
- **HOW:** Decode → convert color → resize → crop → normalize → tensor layout → inference → softmax → rank → display.

The project reuses `../common/project.mk`, `../common/project.cmake`, the existing `.venvs/onnx` and native ONNX Runtime SDK. No common infrastructure is changed.

## 2. Model and pipeline

MobileNetV3-Small uses lightweight convolutional blocks, depthwise convolutions, nonlinear activations, squeeze/excitation and a classifier. We use Torchvision's `MobileNet_V3_Small_Weights.IMAGENET1K_V1` pretrained weights (2,542,856 trainable parameters in the source architecture). The exporter may fold or rearrange parameters; inspect the actual ONNX initializer count instead of assuming it is identical to PyTorch.

```mermaid
flowchart TD
    A[Image file] --> B[OpenCV BGR uint8 HWC]
    B --> C[RGB, resize short edge 256, center crop 224]
    C --> D[Normalize, transpose and batch]
    D --> E[Float32 NCHW 1 x 3 x 224 x 224]
    E --> F[MobileNetV3-Small ONNX Runtime]
    F --> G[Float32 logits 1 x 1000]
    G --> H[Stable softmax and Top-5]
    H --> I[Console, annotated PNG and logits file]
```

| Port | Shape | Type | Meaning |
|---|---|---|---|
| image | `[1,3,224,224]` | FLOAT32 | Normalized RGB NCHW |
| logits | `[1,1000]` | FLOAT32 | Raw ImageNet class scores |

Fixed batch 1 is intentional. Arbitrary source image dimensions are supported by preprocessing; that does not mean the ONNX input shape is dynamic.

## 3. Setup and run

Place this `computer_vision/` directory directly under `robotics/onnx/`, next to `common/` and the earlier labs. On Ubuntu/Debian, install native OpenCV headers and libraries:

```bash
sudo apt update
sudo apt install libopencv-dev
```

Python OpenCV wheels do not provide the C++ development SDK needed by CMake. Use OpenCV 4.x. If you use a custom native OpenCV installation, point CMake at it via `CMAKE_PREFIX_PATH` before `make build`.

From `robotics/onnx/12_computer_vision` install a matching CPU PyTorch/Torchvision pair in the existing environment if not already installed. Use the same package index for both; the official PyTorch installation selector can help choose compatible versions.

```bash
../../.venvs/onnx/bin/python -m pip install torch torchvision \
    --index-url https://download.pytorch.org/whl/cpu
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
```

The first generation needs network access to the official pretrained weights (downloaded by Torchvision and cached under the Torch hub cache). The model is **not trained or randomly initialized** by the generator. It fails rather than silently falling back to random weights. The model is not bundled in this ZIP. A recent ONNX Runtime version supporting the actual exported IR/opset is required on both Python and native sides. Default export requests opset 18, with actual IR preserved. If the modern export fails, inspect the error and package versions first. For comparison, a legacy TorchScript export is available where your PyTorch version still supports it:

```bash
EXPORT_MODE=legacy make generate
```

This requests opset 13; it does not force an old IR. Never edit version numbers to bypass compatibility checks. If switching export mode, regenerate all parity fixtures together. `make clean` removes generated model, fixtures, results and executable but not the original image or Torch hub cache.

Run your own image after the bundled sample parity check:

```bash
VISION_IMAGE=/absolute/path/to/your/image.jpg make run
```

For Python-only or C++-only use `MODE=python` or `MODE=cpp`. The sample is always checked first, so changing `data/sample.png` requires `make generate` again. Custom image logits are saved for optional cross-language comparison. No camera or robot hardware is required; real camera capture is an extension exercise.

## 4. Understand the image tensor

A decoded OpenCV image has shape `[H,W,3]`, type `uint8`, channel order BGR. A 512×512 color image has 786,432 byte-sized values. The included public-domain NASA photo is a real sample image, not synthetic training data. See `data/README.md` for attribution.

1. Convert BGR to RGB. Reordering axes alone does not swap colors.
2. Resize with the shorter edge equal to 256, keeping aspect ratio. For 480×640: resized shape 256×341 (height × width, integer floor).
3. Center-crop 224×224. Both implementations use integer floor for the crop origin.
4. Convert pixels to float32 and divide by 255.
5. Normalize each RGB channel using mean `[0.485,0.456,0.406]` and std `[0.229,0.224,0.225]`.
6. Transpose `[H,W,C]` to `[C,H,W]` and add batch dimension, yielding `[1,3,224,224]`. Make the Python array contiguous; C++ writes channel planes explicitly.

The official weight transform uses bilinear resizing and center cropping. This lab intentionally uses OpenCV `INTER_LINEAR_EXACT` and floor-based crop positions in both languages. The official Torchvision antialiased/PIL resize and rounding can produce slightly different values; do not expect pixel-for-pixel agreement with that separate transform. PyTorch references in this lab use the **same OpenCV input tensor** as ONNX Runtime so export parity is isolated from preprocessing differences.

For RGB pixel `[255,128,0]`, normalized values are approximately `[2.2489,0.2052,-1.8044]`. The RGB means and standard deviations are part of the pretrained model input contract, not calculated from each incoming image.

### Memory

`1 × 3 × 224 × 224 = 150,528` float elements.

`150,528 × 4 = 602,112 bytes = 588 KiB`.

Output logits need `1000 × 4 = 4,000 bytes`. These counts exclude weights, intermediate activations and runtime buffers.

### HWC vs CHW

For a 1×2 image with RGB pixels `[R0,G0,B0]`, `[R1,G1,B1]`, the HWC flat order is `R0 G0 B0 R1 G1 B1`. CHW is `R0 R1 G0 G1 B0 B1`. A reshape alone cannot perform that rearrangement.

```python
x = np.ascontiguousarray(normalized.transpose(2,0,1)[None])
```

The C++ index is `c*224*224 + y*224 + x`. The application-owned vector must live until the inference call finishes.

## 5. Understand conversion and the graph

`src/create_model.py` uses `mobilenet_v3_small(weights=...)`, evaluation mode, and `torch.onnx.export`. It then validates and saves the model, generates ImageNet label names from the exact weight enum, and stores independent PyTorch reference logits and the preprocessed sample tensor. No training occurs. Inspect the graph with `make inspect` or Netron; look for Conv, activations, pooling and linear algebra operators. Exact operator names and counts depend on the exporter and optimizations. Some functions may be folded or fused.

## 6. Runtime and postprocessing

Both applications create a session once on CPU, validate the public input/output interface, and request `logits`. The model returns scores, not percentages. A numerically stable softmax subtracts the largest logit before exponentiating:

`p[i] = exp(z[i] - max(z)) / sum(exp(z[j] - max(z)))`

For example, logits `[2,1,0]` yield probabilities about `[0.6652,0.2447,0.0900]`. Top-5 means five largest scores, not five detected objects. Softmax scores are not guaranteed calibrated probabilities of correctness. ImageNet categories do not cover every robot workspace object, and unknown objects may still receive high scores.

The display includes the actual input crop and predicted labels, not bounding boxes. It does not recognize a person's identity. The output is for learning, not for autonomous motion or safety decisions.

## 7. Verification and performance

- `make generate` saves reference input and logits for the fixed sample from PyTorch.
- Python and C++ independently preprocess the same sample and compare **all 150,528 input elements** to the reference (`atol=2e-6`, `rtol=0`).
- Both compare **all 1,000 logits** to the PyTorch reference (`atol=1e-3`, `rtol=1e-3`). A failed check is an error, not just a warning.
- CTest invokes the native program with the generated model; it requires `make generate` and `make build` first.
- Run application-only tests without ONNX Runtime:

```bash
../../.venvs/onnx/bin/python src/test_pipeline.py
```

The six tests cover the actual sample image, RGB channel order and aspect ratio processing, stable softmax and ranking, nonfinite/wrong-shape logits, missing images, and annotation output. Timings report preprocessing once and P50/P95 of 20 runtime calls after five warm-up calls; this is a learning benchmark, not a robust production performance study. Disk decode is included in preprocessing; annotation is excluded. Python and C++ timings are not strictly identical in API overhead.

Generated files:

```text
model/computer_vision.onnx
build/vision_artifacts/export.onnx             # intermediate exporter artifact
build/vision_artifacts/labels.txt
build/vision_artifacts/reference_input.txt
build/vision_artifacts/reference_logits.txt
build/vision_artifacts/python_sample.png
build/vision_artifacts/cpp_sample.png
build/vision_artifacts/python_sample_logits.txt
build/vision_artifacts/cpp_sample_logits.txt
build/vision_artifacts/*_custom.png             # if VISION_IMAGE is set
build/vision_artifacts/*_custom_logits.txt
```

Optional custom image comparison after both programs have run on the same image:

```bash
../../.venvs/onnx/bin/python - <<'PY'
import numpy as np
from pathlib import Path
p = Path('build/vision_artifacts')
np.testing.assert_allclose(np.loadtxt(p/'python_custom_logits.txt'),
                           np.loadtxt(p/'cpp_custom_logits.txt'),
                           rtol=1e-3, atol=1e-3)
print('Custom image Python/C++ parity passed')
PY
```

If parity fails, compare input preprocessing first (decoder, RGB order, interpolation, rounding, normalization and layout), then runtime versions and model compatibility. JPEG decoding can differ by platform; the bundled PNG avoids that particular variation.

## 8. Practical experiments (restore baseline after each)

| # | Experiment | Verify |
|---|---|---|
| 1 | Run application tests | All six pass |
| 2 | Inspect original and cropped image | Crop matches the displayed input |
| 3 | Calculate one pixel normalization manually | Match NumPy and C++ formula |
| 4 | Inspect flattened CHW tensor | Channel planes are contiguous |
| 5 | Use a different image via `VISION_IMAGE` | Same input shape, different scores |
| 6 | Use portrait and landscape images | Preserve aspect ratio before crop |
| 7 | Temporarily omit BGR→RGB in Python | Sample parity must fail |
| 8 | Temporarily omit normalization | Sample parity must fail |
| 9 | Temporarily use reshape instead of transpose | Sample parity must fail |
| 10 | Inspect model nodes and initializer bytes | Identify familiar ONNX structures |
| 11 | Compare modern and legacy export | Inspect graph differences and verify parity |
| 12 | Check top-5 probabilities and full sum | Full softmax sums to 1 |
| 13 | Compare Python/C++ custom image logits | Match within tolerance |
| 14 | Change thread count and benchmark | Measure rather than assume speedup |
| 15 | Design a camera acquisition adapter | Reuse model preprocessing contract; capture loop stays outside model |

## 9. Knowledge check (answer before reading solutions)

1. What is the difference between HWC and CHW?
2. Why convert BGR to RGB?
3. Why use the pretrained normalization constants?
4. What are the input and output shapes?
5. How many input bytes does one FLOAT32 image tensor require?
6. Why does a 640×480 image work with a fixed 224×224 model?
7. Why use `eval()` before export?
8. What is the difference between a logit and softmax score?
9. Why compare full logits rather than only top-1?
10. Does a high classification score establish that it is safe to move a robot?

Answers: (1) Different axis order and flat layout. (2) The model expects RGB. (3) Match the training input convention. (4) `[1,3,224,224]`, `[1,1000]`. (5) 602,112 bytes. (6) Application preprocessing converts the source dimensions. (7) Inference behavior for layers such as dropout and batch normalization. (8) Raw score versus normalized exponential score. (9) Full parity detects more numerical errors. (10) No; independent safety and control are necessary.

## 10. Mastery checklist

- [ ] I can explain the full camera-to-tensor pipeline.
- [ ] I can explain RGB/BGR, HWC/CHW, resize/crop and normalization.
- [ ] I can compute input memory and interpret model IO.
- [ ] I can export pretrained weights without training.
- [ ] I can inspect the graph, run Python and C++, and pass parity checks.
- [ ] I can interpret logits, top-5 and limitations of classification.
- [ ] I can classify my own image and compare the language implementations.
- [ ] I can explain why image classification differs from detection, VLM and VLA.

## References

- Torchvision MobileNetV3-Small: https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_small.html
- PyTorch ONNX exporter: https://docs.pytorch.org/docs/stable/onnx.html
- OpenCV resizing: https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html
- ONNX Runtime: https://onnxruntime.ai/docs/
- Netron: https://netron.app/

## Delivery verification and limitations

The six Python pipeline tests passed using local OpenCV; a PyTorch/Torchvision architecture-only forward with random weights produced finite `[1,1000]` logits. This was solely a shape check, not a pretrained accuracy test. Pretrained weights are not cached here, and ONNX, ONNX Runtime, onnxscript and native OpenCV/ORT development SDKs are unavailable. Actual pretrained export, ORT parity, full C++ compilation and measured runtime latency remain to be verified locally. No predictions or benchmark numbers have been fabricated.
