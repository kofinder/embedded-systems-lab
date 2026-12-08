<!-- Phase 05 | Folder: 05_io | Model: io.onnx -->

# Lesson 05 — ONNX IO (Input and Output)

**Learning goal:** understand what enters and leaves an ONNX model, why an IO contract matters, when to validate it, where it is stored, and how to implement it in Python and C++.

Prerequisites: Tensor, Operator, Node and Attribute. This lab uses the existing `../common/` infrastructure, `robotics/.venvs/onnx` and native SDK in `robotics/third_party/onnxruntime` (or your configured SDK path). No new virtual environment is needed.

## 1. WHAT — Model IO

An ONNX model exposes named graph inputs and outputs. Tensor-valued IO has an element type and a shape specification. The model describes these values using `ValueInfoProto`; the application supplies actual buffers at runtime.

```text
Application -> graph inputs -> nodes -> graph outputs -> application
                 X,B,gain       Z          Y,score
```

A node input/output is a name referencing a value. A graph input/output is a public interface entry. An intermediate value is internal unless explicitly exposed as a graph output. A graph output may also be consumed by another node.

| Representation | Responsibility |
|---|---|
| ValueInfoProto | Name and type information, including tensor shape |
| TensorProto | Serialized actual tensor values (e.g. weights) |
| NumPy ndarray | Actual Python numerical buffer |
| Ort::Value | Runtime value, including a tensor backed by a buffer |

## 2. WHY — Interface contracts

The runtime must know how to interpret a buffer. Six float elements could be a vector `[6]`, a matrix `[2,3]`, or `[3,2]`. A correct element count alone is insufficient. A FLOAT model input is not a DOUBLE input; a rank-0 scalar is not a one-element vector. Names determine which input receives which data.

A well-defined interface lets Python and C++ execute the same saved model. It also helps detect mismatches early rather than silently processing incorrect data. Model-compatible shape does not guarantee correct semantic layout (RGB vs BGR, degrees vs radians, normalization, etc.). Document those separately.

## 3. WHEN — Model development lifecycle

| Stage | IO responsibility |
|---|---|
| Model authoring/export | Define public names, types, ranks and dimensions |
| Model validation | Check graph consistency and operator compatibility |
| Application startup | Discover model IO metadata |
| Preprocessing | Convert data to the required type, shape and layout |
| Inference | Bind names to actual tensors, select outputs |
| Postprocessing | Interpret outputs using their documented meaning |
| Debugging | Inspect intermediate values via a debugging model |
| Deployment | Test fixed/dynamic sizes and reject incompatible input |

## 4. WHERE — Model structure

```text
ModelProto
└── GraphProto
    ├── input[]       : ValueInfoProto (X, B, gain)
    ├── node[]        : NodeProto (Add, Mul, MatMul)
    ├── value_info[]  : ValueInfoProto (Z)
    └── output[]      : ValueInfoProto (Y, score)
```

`ValueInfoProto.name` identifies a graph value. `type.tensor_type.elem_type` identifies its element type; `type.tensor_type.shape.dim` contains its dimension descriptors. Inspect presence using `HasField`, not the numeric default, since a dimension of zero is distinct from an unknown dimension.

| Shape passed to helper | Rank | Meaning |
|---|---:|---|
| `[2, 3]` | 2 | fixed 2 rows, 3 columns |
| `["N", 3]` | 2 | symbolic batch, fixed features |
| `[None, 3]` | 2 | anonymous unknown first dimension |
| `[3]` | 1 | fixed three-element vector |
| `[]` | 0 | scalar, one element |
| `[0]` | 1 | empty vector, zero elements |
| `None` | unknown | absent shape information |

The last row is a helper/API representation of unknown rank; top-level graph IO in this lab must have a declared rank. The inspector prints it as a standalone example, not a validated model input. Named symbolic dimensions express equality relationships when the same name occurs; not every runtime enforces all such relationships across inputs. Applications should validate required semantic constraints themselves. Dynamic dimensions do not imply dynamic rank, arbitrary feature count or unlimited supported memory. This lab exercises positive batch sizes 1, 2 and 4 only.

## 5. HOW — Our model

All inputs and outputs are FLOAT (float32). IR 8, opset 13, CPU execution, no initializers. The graph is a toy feature transformation and scoring example, not a trained model or a real robot controller.

| Role | Name | Shape | Meaning |
|---|---|---|---|
| Input | X | `[N,3]` | N rows of three features |
| Input | B | `[3]` | Fixed-length vector, values supplied at runtime |
| Input | gain | `[]` | Scalar multiplier, supplied at runtime |
| Intermediate | Z | `[N,3]` | X+B |
| Output | Y | `[N,3]` | Z multiplied by gain |
| Output | score | `[N]` | One dot product of each Y row with B |

```mermaid
flowchart TD
    X[X: N x 3] --> A[Add]
    B[B: 3] --> A
    A -->|Z| M[Mul]
    G[gain: scalar] --> M
    M -->|Y| O[Y: public output]
    M --> D[MatMul]
    B --> D
    D --> S[score: public output]
```

For N=2, X=[[1,2,3],[4,5,6]], B=[1,2,3], gain=2:

```text
Z = X + B = [[2,4,6], [5,7,9]]
Y = Z * 2 = [[4,8,12], [10,14,18]]
score = Y @ B = [56,92]
```

The second row score is 10*1+14*2+18*3=92. `Y` is both a public output and an input to MatMul. `B` is a required graph input, not an initializer, even though its example values are constant. Gain is a graph input, not an attribute; change it during inference without regenerating the model.

### 5.1 Author model IO (create_model.py)

```python
from onnx import helper, TensorProto
X = helper.make_tensor_value_info('X', TensorProto.FLOAT, ['N', 3])
gain = helper.make_tensor_value_info('gain', TensorProto.FLOAT, [])
```

These are specifications, not actual buffers. `make_node` links values by name. `make_graph` lists public IO separately from nodes and intermediate information. `checker.check_model` validates the model; shape inference fills or refines static metadata, not actual input data.

### 5.2 Inspect metadata (inspect_model.py)

Read `model.graph.input`, `.output` and `.value_info`. Inspect fixed and symbolic dimensions, scalar rank and raw protobuf. Use Netron at https://netron.app/ to visualize the saved model. The symbolic N is not an allocated buffer length.

### 5.3 Python runtime IO (inference.py)

```python
import numpy as np
import onnxruntime as ort
session = ort.InferenceSession('model/io.onnx', providers=['CPUExecutionProvider'])
for spec in session.get_inputs():
    print(spec.name, spec.type, spec.shape)
feed = {'X': np.array([[1,2,3],[4,5,6]], dtype=np.float32),
        'B': np.array([1,2,3], dtype=np.float32),
        'gain': np.array(2, dtype=np.float32)}
y, score = session.run(['Y','score'], feed)
score_only = session.run(['score'], feed)[0]
```

`run(None, feed)` requests all public outputs in model order. An explicit list controls which outputs are returned and their order. Requesting internal `Z` fails unless a model exposes it. The dictionary maps names, not positional indices. `np.array(2)` is rank 0; `np.array([2])` is rank 1. `np.float32` is necessary here because NumPy often defaults to a different type.

### 5.4 C++ runtime IO (main.cpp)

The runtime reports metadata via `GetInputCount`, `GetInputNameAllocated`, `GetInputTypeInfo`, and corresponding output methods. `GetShape()` can contain negative placeholders for dynamic dimensions; do not allocate buffers from them directly. `GetSymbolicDimensions` provides symbolic names when available. Actual runtime tensors have concrete shapes. Keep allocated name owners alive if using their pointers later.

```cpp
std::vector<float> x{1,2,3,4,5,6};
std::vector<int64_t> shape{2,3};
auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
auto value = Ort::Value::CreateTensor<float>(mem, x.data(), x.size(),
                                             shape.data(), shape.size());
float gain = 2.0f;
auto scalar = Ort::Value::CreateTensor<float>(mem, &gain, 1, nullptr, 0);
```

These overloads wrap user-owned data; keep the buffers alive and do not resize or invalidate them while used. `Run` pairs input names with the corresponding `Ort::Value` instances. Output names determine output order. Verify each returned tensor's concrete shape, element type and contents before interpreting results. This lab lets ORT allocate output tensors; it does not use the advanced device-oriented `Ort::IoBinding` API.

## 6. Build and run

Extract the archive into `robotics/onnx/` alongside `common/`.

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx/05_io
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make run
make test
```

`make setup` is optional if shared dependencies are already installed. `make build ONNXRUNTIME_ROOT=/path/to/sdk` overrides the SDK location. `make clean` removes generated artifacts for this lab. `make generate` recreates the saved model. `make help` shows shared commands.

Expected metadata (format may differ): X FLOAT [N,3], B FLOAT [3], gain FLOAT [], Y FLOAT [N,3], score FLOAT [N]. For N=1, score=[56]; N=2, score=[56,92]; N=4, score=[56,92,128,164]. Both inference programs check all output shapes, types and values, selected outputs and reversed output order. Python additionally checks six intentionally invalid requests.

Reference-only execution without ONNX Runtime (does not test the saved model):

```bash
../../.venvs/onnx/bin/python src/inference.py --reference-only
g++ -std=c++17 -DREFERENCE_ONLY src/main.cpp -o /tmp/onnx_io_reference
/tmp/onnx_io_reference
```

## 7. EXPERIMENT — Practice

Restore the original code after each experiment. When altering model semantics, update both reference calculations and model metadata. Always regenerate after editing model authoring code, but not for ordinary compatible input changes.

| # | Experiment | Expected result |
|---:|---|---|
| 1 | Run `make inspect`; locate the raw X protobuf | `dim_param` N and `dim_value` 3 |
| 2 | Add N=8 to the Python loop | Output shapes [8,3] and [8] without regeneration |
| 3 | Change gain from 2 to 3 in sample() | Different Y and score; same model |
| 4 | Change B to [3,2,1] | Different values; same shapes |
| 5 | Reverse the insertion order of the feed dictionary | Same results because binding is by name |
| 6 | Request score only, then request score and Y in reverse order | Output list follows requested order |
| 7 | Run missing-input, wrong-name and wrong-type tests | Runtime rejects invalid requests |
| 8 | Run rank and fixed-dimension mismatch tests | Runtime rejects even when some element counts match |
| 9 | Request internal Z | Runtime rejects non-public output name |
| 10 | Fix N=2 in X, Z, Y and score declarations, regenerate | N=2 works; N=1 and N=4 should fail (temporarily run only N=2 for positive checks) |
| 11 | Add Z to the graph outputs using its ValueInfoProto, regenerate | Z becomes requestable; update Python's reference/output set and C++ if testing Z |
| 12 | Compare scalar `np.array(2)` and vector `np.array([2])` | Different shapes/ranks despite same element count; follow declared rank |
| 13 | Change X shape to `[None,3]` and corresponding output metadata to anonymous dims | Inspect the difference; shape inference may introduce symbols |
| 14 | Change C++ N=4 to N=8 | Rebuild native program; buffer size and output shapes change |

## 8. Robotics applications

| Data | Example interface | Important contract beyond shape |
|---|---|---|
| IMU samples | FLOAT [N,6] | channel order, units, timestamps |
| Six-axis joints | FLOAT [N,6] | joint order, radians vs degrees |
| RGB camera | FLOAT [N,3,480,640] | NCHW, RGB order, normalization |
| LiDAR points | FLOAT [N,3] | coordinate frame and units |
| Trajectory | FLOAT [N,6] | time step, limits, actuator mapping |
| Classification | FLOAT [N,K] | class mapping, logits vs probabilities |

These are illustrative interfaces, not universal formats. A valid output tensor does not guarantee a safe physical action. Robotics applications require independent limits, validation and safety control.

## 9. VERIFY — Knowledge check

Try answering before reading the answer key.

1. What is the difference between graph input and node input?
2. What does `ValueInfoProto` contain? Does it store the input buffer?
3. What is fixed in `[N,3]`, and what can vary?
4. Why are `[]`, `[1]`, `[0]` and `None` different?
5. What is the byte size of FLOAT X with N=4?
6. Can a graph output also feed another node?
7. Why can gain change without regenerating the model?
8. Does `run(['score','Y'], feed)` return Y first?
9. Can `session.run(['Z'], feed)` work on the original model?
10. Why should a C++ application not allocate memory directly from a dynamic shape placeholder?

### Answer key

1. A graph input is public; a node input references any available value, including internal values.
2. Name and type information; for tensors, element type and shape. No input buffer.
3. Three features and rank 2 are fixed; N can vary within supported runtime/model limits.
4. Scalar (one element), one-element vector, empty vector, and unspecified shape/rank, respectively.
5. 4*3*4=48 bytes of raw tensor data.
6. Yes: Y is also consumed by MatMul in this lab.
7. Gain is a runtime graph input, not an attribute or fixed initializer.
8. No, score is returned first.
9. No, Z is internal; expose it as a graph output in a debug model first.
10. Symbolic/unknown dimensions must be resolved to concrete sizes for actual allocation.

## 10. Mastery checklist

- [ ] Explain WHAT a model IO contract is and WHY it is necessary.
- [ ] Explain WHEN and WHERE IO metadata and actual values exist.
- [ ] Distinguish graph inputs/outputs, node ports and intermediates.
- [ ] Identify ValueInfoProto fields, fixed and symbolic dimensions.
- [ ] Distinguish rank-0 scalar, vector and unknown rank.
- [ ] Bind multiple inputs by name in Python and C++.
- [ ] Select outputs and verify requested order.
- [ ] Run multiple batch sizes with one model.
- [ ] Explain failures caused by incorrect name, type, rank and shape.
- [ ] Calculate the reference output by hand and verify runtime results.
- [ ] Understand C++ input-buffer ownership and output metadata.
- [ ] Complete the experiments without blindly copying code.

Next lesson: **Initializer — stored tensor values, weights and biases**.

## References

- [ONNX IR specification](https://onnx.ai/onnx/repo-docs/IR.html)
- [ONNX Shape Inference](https://onnx.ai/onnx/repo-docs/ShapeInference.html)
- [ONNX shape annotations](https://onnx.ai/onnx/repo-docs/ShapeAnnotationSemantics.html)
- [ONNX Broadcasting](https://onnx.ai/onnx/repo-docs/Broadcasting.html)
- [ONNX MatMul](https://onnx.ai/onnx/operators/onnx__MatMul.html)
- [ONNX Runtime Python tutorial](https://onnxruntime.ai/docs/api/python/tutorial.html)
- [ONNX Runtime C++ API](https://onnxruntime.ai/docs/api/c/)
