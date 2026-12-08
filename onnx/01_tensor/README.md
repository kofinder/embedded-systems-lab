<!-- Phase 01 | Folder: 01_tensor | Model: tensor.onnx -->

# ONNX Learning Lab 01 — Tensor Fundamentals

> **Learning objective:** Understand what a tensor is, why AI uses tensors, when and where they appear, and how real-world robotics data becomes tensor data.

This lesson belongs to `embedded-systems-lab/robotics/onnx/01_tensor/`. It uses NumPy to explain tensor fundamentals before introducing ONNX model execution. No model training or physical robot is required.

## Table of contents

1. [What is a tensor?](#1-what-is-a-tensor)
2. [Tensor properties](#2-tensor-properties)
3. [Why does AI need tensors?](#3-why-does-ai-need-tensors)
4. [When are tensors used?](#4-when-are-tensors-used)
5. [Where are tensors used in robotics?](#5-where-are-tensors-used-in-robotics)
6. [How are tensors stored in memory?](#6-how-are-tensors-stored-in-memory)
7. [How tensors relate to ONNX](#7-how-tensors-relate-to-onnx)
8. [Practical laboratory](#8-practical-laboratory)
9. [Knowledge check](#9-knowledge-check)
10. [Mastery checklist](#10-mastery-checklist)

## 1. What is a tensor?

In machine learning and ONNX, a dense tensor is a multidimensional array of elements with a common data type.

In programming terms, it is a data structure with values, a shape and an element type. The values may represent measurements, pixels, model weights, token IDs or other information.

```text
Tensor = Data + Shape + Element Data Type
```

A scalar, vector and matrix are all special cases of tensors. The **rank** of a tensor is the number of axes (dimensions) it has.

| Tensor | Rank | Example shape | Example application |
|---|---:|---|---|
| Scalar (0D) | 0 | `[]` | Temperature |
| Vector (1D) | 1 | `[3]` | Accelerometer XYZ |
| Matrix (2D) | 2 | `[2, 3]` | Two XYZ measurements |
| 3D tensor | 3 | `[3, 2, 3]` | Three matrices, e.g. RGB channels |
| 4D tensor | 4 | `[1, 3, 480, 640]` | Batch of RGB images (NCHW) |

### 1.1 Scalar — rank 0

A scalar represents one value, such as a temperature of 36.5 °C.

```text
36.5

Shape: []
Rank:  0
Size:  1 element
```

```python
import numpy as np

temperature = np.array(36.5, dtype=np.float32)
print(temperature.shape)  # ()
print(temperature.ndim)   # 0
```

An empty shape does not mean empty data. A scalar contains one element. A vector with shape `[1]` also contains one element, but its rank is 1.

### 1.2 Vector — rank 1

A vector is a one-dimensional array. An accelerometer may measure acceleration along three spatial directions.

```text
          X     Y     Z
        +-----+-----+-----+
        | 0.1 | 0.2 | 9.8 |
        +-----+-----+-----+

Shape: [3]
Rank:  1
Size:  3 elements
```

```python
acceleration = np.array([0.1, 0.2, 9.8], dtype=np.float32)
```

**Important:** A 3D physical sensor is not automatically a rank-3 tensor. A single XYZ measurement has three values along one tensor axis, so its shape is `[3]` and its rank is 1.

### 1.3 Matrix — rank 2

A matrix has two axes. For example, two accelerometer measurements, each with three components:

```text
                 Axis 1: features
                   X     Y     Z
                +-----+-----+-----+
Axis 0: sample 0| 0.1 | 0.2 | 9.8 |
        sample 1| 0.2 | 0.1 | 9.7 |
                +-----+-----+-----+

Shape: [2, 3]
Rank:  2
Size:  6 elements
```

```python
samples = np.array([
    [0.1, 0.2, 9.8],
    [0.2, 0.1, 9.7],
], dtype=np.float32)
```

Here axis 0 represents samples; axis 1 represents features. These meanings come from the application, not from the tensor itself.

### 1.4 Three-dimensional tensor — rank 3

A rank-3 tensor can be viewed as a collection of matrices. For example, an RGB image with two rows and three columns using CHW (channels, height, width) layout:

```text
Red channel       Green channel     Blue channel
+---+---+---+     +---+---+---+     +---+---+---+
|255|  0|  0|     |  0|255|  0|     |  0|  0|255|
| 10| 20| 30|     | 40| 50| 60|     | 70| 80| 90|
+---+---+---+     +---+---+---+     +---+---+---+

Shape: [3, 2, 3] = [channels, height, width]
Rank:  3
Size:  3 × 2 × 3 = 18 elements
```

```python
rgb = np.array([
    [[255, 0, 0], [10, 20, 30]],
    [[0, 255, 0], [40, 50, 60]],
    [[0, 0, 255], [70, 80, 90]],
], dtype=np.uint8)
```

Another rank-3 example is sensor history from two robots over four time steps, with three acceleration features per measurement: `[2, 4, 3]` (robot, time, feature).

### 1.5 Four-dimensional tensor — rank 4

A batch dimension allows a model to process multiple samples together. For a batch of one RGB image:

```text
Shape: [1, 3, 480, 640]
         N  C    H    W

N = number of images (batch)
C = number of channels
H = image height
W = image width
```

```python
batch = np.zeros((1, 3, 480, 640), dtype=np.float32)
```

ONNX does not require every image model to use NCHW. Some use NHWC (`[1, 480, 640, 3]`). Always check the model's specification.

## 2. Tensor properties

Consider this tensor:

```python
X = np.array([[1, 2, 3], [4, 5, 6]], dtype=np.float32)
```

| Property | Value | Meaning |
|---|---|---|
| Data | `[[1,2,3],[4,5,6]]` | Actual numerical values |
| Shape | `[2, 3]` | Length of each axis |
| Rank | `2` | Number of axes |
| Axis 0 | `2` rows | First dimension |
| Axis 1 | `3` columns | Second dimension |
| Size | `6` | Total elements |
| Data type | `float32` | Type of each element |
| Item size | `4 bytes` | Bytes per element |
| Raw data size | `24 bytes` | Element count × item size |

`X` is a Python variable name. ONNX graph values have their own names, which are used to connect nodes and bind inputs and outputs.

```text
Rank          = length(shape)
Element count = product(shape)
Raw bytes     = element count × bytes per element
```

The product of an empty shape is 1 (scalar). If any dimension is zero, the element count is zero.

### Common numeric types

| ONNX type | NumPy type | Bytes per element | Typical use |
|---|---|---:|---|
| FLOAT | `float32` | 4 | Neural network inputs and weights |
| FLOAT16 | `float16` | 2 | Reduced-precision computation |
| DOUBLE | `float64` | 8 | High-precision numerical calculations |
| UINT8 | `uint8` | 1 | Raw image pixels (0–255) |
| INT8 | `int8` | 1 | Quantized models |
| INT32 | `int32` | 4 | Integer data |
| INT64 | `int64` | 8 | Indices, shapes, token IDs |

Not every ONNX operator supports every data type. Use the type required by the model and operator schema.

## 3. Why does AI need tensors?

AI models perform mathematical computations. Real-world information must be represented numerically in a form that matches the model's expected input.

```mermaid
flowchart TD
    A[Camera / IMU / LiDAR / Robot state] --> B[Data acquisition]
    B --> C[Preprocessing: shape, type, normalization]
    C --> D[Input tensor]
    D --> E[AI model: computational graph]
    E --> F[Output tensor]
    F --> G[Postprocessing]
    G --> H[Application decision or validated robot command]
```

For example, a camera supplies pixel values. A vision model might expect a resized image, converted to RGB, normalized to floating-point values and rearranged into NCHW layout. The tensor is the resulting numeric representation, not the camera or an image file itself.

Tensors make it possible to:

- Represent many related values in a common structure.
- Apply mathematical operations across samples, channels and features.
- Store model parameters, including weights and biases.
- Process multiple samples in a batch.
- Use efficient numerical kernels on CPUs, GPUs and supported accelerators.
- Exchange data between model operations and application code.

Tensors alone do not give a model intelligence. The model's operations, parameters and training determine what it can compute.

## 4. When are tensors used?

Tensors are used throughout the machine learning lifecycle.

| Development stage | Tensor usage | Robotics example |
|---|---|---|
| Data collection | Represent sensor measurements | IMU readings `[6]` |
| Preprocessing | Resize, normalize and reorganize data | Convert camera pixels to model input |
| Training | Represent training samples and targets | Batched sensor histories `[32, 100, 6]` |
| Model parameters | Store weights and biases | Linear weights `[6, 4]` |
| Model inference | Supply model inputs | Current robot state `[1, 6]` |
| Intermediate computation | Transfer results between nodes | Hidden features `[1, 4]` |
| Postprocessing | Interpret model outputs | Convert scores into a predicted class |
| Robotics | Represent robot states and predicted actions | Joint trajectory `[100, 6]` |

During training, parameters may be updated. During ordinary inference, learned parameters are usually fixed and the model computes outputs for new inputs.

## 5. Where are tensors used in robotics?

The following shapes are illustrative conventions, not universal requirements.

| Real-world data | Example tensor shape | Rank | Meaning of dimensions |
|---|---|---:|---|
| Temperature | `[]` | 0 | Single measurement |
| Accelerometer XYZ | `[3]` | 1 | X, Y, Z acceleration |
| Accelerometer + gyroscope | `[6]` | 1 | Three acceleration + three angular velocity values |
| Six-axis robot joint positions | `[6]` | 1 | Six joint positions |
| Robot transformation matrix | `[4, 4]` | 2 | Homogeneous rigid-body transform |
| Grayscale camera | `[480, 640]` | 2 | Height, width |
| RGB camera (CHW) | `[3, 480, 640]` | 3 | Channels, height, width |
| Batch of RGB images (NCHW) | `[1, 3, 480, 640]` | 4 | Batch, channels, height, width |
| LiDAR point cloud (XYZ) | `[10000, 3]` | 2 | Points, coordinates |
| Robot trajectory | `[100, 6]` | 2 | Time steps, joints |

### 5.1 IMU (inertial measurement unit)

```python
imu = np.array([
    0.1, 0.2, 9.8,     # ax, ay, az (m/s²)
    0.01, 0.02, 0.03, # gx, gy, gz (rad/s)
], dtype=np.float32)
```

One reading has shape `[6]`. Storing 100 readings gives shape `[100, 6]`. Storing eight such sequences as a batch gives `[8, 100, 6]`.

Although all elements are floats, their physical units may differ. Shape and data type do not encode units, calibration, coordinate frames or timestamps. Your application must define those separately.

### 5.2 Robot joint positions and trajectory

```python
joint_positions = np.array([
    0.0, 0.5, -0.3, 1.2, 0.1, -0.2
], dtype=np.float32)  # Example angles in radians

trajectory = np.tile(joint_positions, (100, 1))
```

- Joint positions: `[6]` — one state with six joint angles.
- Trajectory: `[100, 6]` — 100 time steps with six joint angles each.

The repeated positions are demonstration data, not a planned motion. A real controller must validate joint limits, velocity, acceleration, timing and collision constraints before commanding hardware.

### 5.3 Robot transformation matrix

```python
transform = np.array([
    [1, 0, 0, 0.5],
    [0, 1, 0, 0.2],
    [0, 0, 1, 0.3],
    [0, 0, 0, 1.0],
], dtype=np.float32)
```

Shape `[4, 4]`. In this example, the rotation is identity and the translation is `(0.5, 0.2, 0.3)` metres under a column-vector convention. The matrix is not a batch of four robot states.

### 5.4 Camera — HWC to NCHW

```python
# Simulated RGB image from a camera, not a live camera frame.
image = np.zeros((480, 640, 3), dtype=np.uint8)

# Example model expects RGB, FLOAT32, [0, 1] and NCHW.
normalized = image.astype(np.float32) / np.float32(255.0)
chw = normalized.transpose(2, 0, 1)
nchw = np.ascontiguousarray(chw[np.newaxis, ...])

print(image.shape)  # (480, 640, 3)
print(chw.shape)    # (3, 480, 640)
print(nchw.shape)   # (1, 3, 480, 640)
```

Transpose changes axis order; reshape alone does not perform the correct HWC-to-CHW conversion. Actual preprocessing depends on the model, including RGB/BGR order, resizing and normalization.

### 5.5 LiDAR point cloud

```python
points = np.zeros((10000, 3), dtype=np.float32)
points[0] = [1.0, 0.5, 2.0]  # Example XYZ point in metres
```

Each row represents one point in 3D space. The point cloud tensor is rank 2, not rank 3. A sensor may produce variable point counts or extra features such as intensity; some models require padding, sampling or a different representation.

## 6. How are tensors stored in memory?

A contiguous row-major tensor can be represented by a flat buffer and its shape.

```text
Logical shape [2, 3]:       Flat memory buffer:
+---+---+---+                +---+---+---+---+---+---+
| 1 | 2 | 3 |                | 1 | 2 | 3 | 4 | 5 | 6 |
+---+---+---+                +---+---+---+---+---+---+
| 4 | 5 | 6 |  byte offsets   0   4   8  12  16  20
+---+---+---+
```

For float32, each element occupies 4 bytes. The row stride is 12 bytes and the column stride is 4 bytes.

```python
X = np.array([[1, 2, 3], [4, 5, 6]], dtype=np.float32)
print(X.strides)   # (12, 4), in bytes
print(X.nbytes)    # 24
print(X[1, 2])    # 6.0
```

For this contiguous row-major matrix:

```text
flat index  = row × columns + column
byte offset = flat index × bytes per element
X[1, 2]     = element at offset (1 × 3 + 2) × 4 = 20 bytes
```

NumPy slices and transposes may be non-contiguous. Use `np.ascontiguousarray()` when an external API requires contiguous row-major memory. Raw data size does not include array metadata, allocator overhead or runtime working memory.

### C++ representation

```cpp
#include <cstdint>
#include <vector>

std::vector<float> data = {1, 2, 3, 4, 5, 6};
std::vector<int64_t> shape = {2, 3};
```

On the typical ONNX Runtime target, `float` is 32 bits. When wrapping a caller-owned buffer with `Ort::Value::CreateTensor<float>()`, keep the buffer alive and do not invalidate its pointer while the runtime tensor uses it. The shape product must match the data element count.

## 7. How tensors relate to ONNX

```text
ONNX model file                         Application / runtime
----------------                        ---------------------
ValueInfoProto: X                       NumPy array / C++ buffer
  type: FLOAT                             actual data: 1,2,3,4,5,6
  shape: [2,3]                            shape: [2,3]
          |                                      |
          +-------------- input binding ---------+
                             |
                          Identity
                             |
                         Output Y
```

| Representation | Role |
|---|---|
| `TensorProto` | Serialized tensor data, commonly used for weights and constants |
| `ValueInfoProto` | Describes a graph value, including tensor type and shape when specified |
| `numpy.ndarray` | Actual numerical input/output data in Python |
| `Ort::Value` | ONNX Runtime value, which may contain a tensor |

### Create actual tensor data versus a specification

```python
from onnx import helper, TensorProto, numpy_helper

stored = helper.make_tensor(
    name="W", data_type=TensorProto.FLOAT,
    dims=[2, 3], vals=[1, 2, 3, 4, 5, 6],
)

spec = helper.make_tensor_value_info(
    name="X", elem_type=TensorProto.FLOAT, shape=[2, 3],
)

print(numpy_helper.to_array(stored))  # Actual data
print(spec)                          # Name, type and shape; no values
```

Your Tensor lab uses an `Identity` node: `Y = X`. It demonstrates how runtime values satisfy model specifications and travel through a graph. It is not a trained AI predictor.

## 8. Practical laboratory

### 8.1 Prepare the existing environment

From the `robotics/onnx/01_tensor/` directory:

```bash
source ../../.venvs/onnx/bin/activate
make setup
```

The existing project scripts already use the shared virtual environment; activating it here is useful for running Python snippets manually. No new environment is necessary.

### 8.2 Exercise: inspect robotics tensor properties

Save the following as `src/tensor_examples.py` if you want a separate practice program:

```python
import numpy as np


def inspect(name, tensor):
    print(f"\n{name}")
    print(f"  shape:    {list(tensor.shape)}")
    print(f"  rank:     {tensor.ndim}")
    print(f"  size:     {tensor.size}")
    print(f"  dtype:    {tensor.dtype}")
    print(f"  bytes:    {tensor.nbytes}")
    print(f"  strides:  {tensor.strides}")


examples = {
    "Temperature": np.array(36.5, dtype=np.float32),
    "Accelerometer": np.zeros(3, dtype=np.float32),
    "IMU": np.zeros(6, dtype=np.float32),
    "Robot joint positions": np.zeros(6, dtype=np.float32),
    "Robot transform": np.eye(4, dtype=np.float32),
    "Grayscale camera": np.zeros((480, 640), dtype=np.uint8),
    "RGB camera CHW": np.zeros((3, 480, 640), dtype=np.uint8),
    "RGB batch NCHW": np.zeros((1, 3, 480, 640), dtype=np.float32),
    "LiDAR XYZ": np.zeros((10000, 3), dtype=np.float32),
    "Robot trajectory": np.zeros((100, 6), dtype=np.float32),
}

for name, tensor in examples.items():
    inspect(name, tensor)
```

Run:

```bash
python src/tensor_examples.py
```

Expected raw data sizes for selected examples:

| Example | Elements | Bytes |
|---|---:|---:|
| Temperature (float32) | 1 | 4 |
| IMU (float32) | 6 | 24 |
| Transform (float32) | 16 | 64 |
| Grayscale camera (uint8) | 307,200 | 307,200 |
| RGB camera (uint8) | 921,600 | 921,600 |
| RGB batch (float32) | 921,600 | 3,686,400 |
| LiDAR (float32) | 30,000 | 120,000 |
| Trajectory (float32) | 600 | 2,400 |

### 8.3 Exercise: run the existing ONNX project

```bash
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
```

The C++ steps require the native ONNX Runtime SDK and a configured C++ toolchain. Inspect `model/tensor.onnx` with [Netron](https://netron.app/) if desired.

### 8.4 Experiment and verify

| Experiment | Expected observation |
|---|---|
| Change the six input values but retain shape `[2, 3]` and float32 | Identity returns the new values |
| Change input shape to `[3, 2]` without changing the fixed-shape model | Runtime rejects the shape |
| Change the input type to int32 without changing the FLOAT model | Runtime rejects the element type |
| Reshape a six-element NumPy array from `[2, 3]` to `[6]` | Rank changes; element count stays six |
| Transpose a `[2, 3]` matrix | Shape becomes `[3, 2]`; axis order changes |
| Compare float32 and float16 arrays of the same shape | Raw float16 data uses half the bytes |

Restore the original source settings before running the original C++ test. If you want to change the model itself, update its input/output specifications and both inference programs as needed, then regenerate it.

## 9. Knowledge check

Try answering these questions without looking at the answers.

1. What three basic properties describe a dense tensor?
2. What is the difference between `[]` and `[1]`?
3. Why is an XYZ accelerometer reading a rank-1 tensor?
4. What is the rank and element count of `[100, 6]`?
5. What does each axis of `[1, 3, 480, 640]` mean under NCHW?
6. How much raw memory does that image batch require with float32?
7. Why is a LiDAR point cloud of shape `[10000, 3]` rank 2?
8. Why should an application use transpose instead of reshape to convert HWC into CHW?
9. What is the difference between `TensorProto` and `ValueInfoProto`?
10. Why can two tensors with the same element count still be incompatible with a model?

<details>
<summary>Show answers</summary>

1. Data, shape and element data type.
2. `[]` is rank 0; `[1]` is rank 1. Both contain one element.
3. The three spatial components form a single axis with three elements.
4. Rank 2; 600 elements.
5. Batch, channels, height and width.
6. 3,686,400 bytes (approximately 3.52 MiB), excluding overhead.
7. It has two axes: point index and coordinate component.
8. Transpose permutes axes and keeps each value associated with its correct channel and pixel; reshape alone does not perform this permutation.
9. `TensorProto` represents stored tensor data; `ValueInfoProto` describes a graph value's type and shape without storing its actual runtime values.
10. A model may require a particular rank, axis lengths, axis meanings and data type, not merely a total number of elements.

</details>

## 10. Mastery checklist

- [ ] **WHAT:** Explain scalar, vector, matrix and higher-rank tensors.
- [ ] **WHAT:** Explain shape, rank, axis, size, element type and strides.
- [ ] **WHY:** Explain how real-world information becomes numerical model inputs.
- [ ] **WHEN:** Identify tensor usage across the machine learning lifecycle.
- [ ] **WHERE:** Describe tensor shapes for IMU, camera, LiDAR, joint positions and trajectories.
- [ ] **HOW:** Create and inspect tensors with NumPy.
- [ ] **HOW:** Calculate raw memory consumption and element offsets.
- [ ] **HOW:** Distinguish `TensorProto`, `ValueInfoProto` and runtime tensor values.
- [ ] **VERIFY:** Run Python and C++ Identity inference and explain the output.
- [ ] **VERIFY:** Predict and explain shape and data type mismatch errors.

### Summary

```text
Real-world information → Numeric representation → Tensor
Tensor → ONNX node operations → Output tensor → Application
```

A tensor is the data. An operator defines a computation. A node applies that computation to values. A graph connects nodes. A model packages the graph and its associated information for deployment.

**Next lesson:** `operator/` — learn how operations transform tensor values and shapes.

### Further reading

- [ONNX concepts](https://onnx.ai/onnx/intro/concepts.html)
- [ONNX intermediate representation](https://onnx.ai/onnx/repo-docs/IR.html)
- [NumPy ndarray](https://numpy.org/doc/stable/reference/arrays.ndarray.html)
- [ONNX Runtime documentation](https://onnxruntime.ai/docs/)
