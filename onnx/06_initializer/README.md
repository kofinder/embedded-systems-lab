<!-- Phase 06 | Folder: 06_initializer | Model: initializer.onnx -->

# Lesson 06 — ONNX Initializer

**Prerequisites:** Tensor, Operator, Node, Attribute and IO labs.  
**Goal:** understand stored tensor values, model parameters, constant data and runtime inputs using Python and C++17.

## 1. WHAT — What is an initializer?

An initializer is a named tensor registered in `GraphProto.initializer`. In this lab it contains actual FLOAT32 values, dimensions and a name. A node consumes it through a matching input value name. It is not a node, an operator, or an attribute.

```text
ModelProto
└── GraphProto
    ├── input: X (ValueInfoProto)
    ├── initializer: W, B (TensorProto, actual values)
    ├── node: LinearNode, BiasNode (NodeProto)
    ├── value_info: Z (ValueInfoProto)
    └── output: Y (ValueInfoProto)
```

Dense initializers use `TensorProto`; ONNX also has a separate sparse initializer field. This lesson focuses on dense tensors.

| Property | W | B |
|---|---|---|
| Role | Weight matrix | Bias vector |
| Shape | `[3, 2]` | `[2]` |
| Rank | 2 | 1 |
| Element type | FLOAT32 | FLOAT32 |
| Element count | 6 | 2 |
| Raw tensor data | 24 bytes | 8 bytes |
| Consumer | MatMul | Add |

Total raw tensor payload: 32 bytes. The serialized file is larger because it includes the graph, names, shape/type metadata, encoding overhead, etc. Typed-field protobuf storage may have additional overhead. Larger models may store tensor data in external files referenced by their model, rather than embedding all bytes in the `.onnx` file.

## 2. WHY — Why do we need initializers?

An AI model normally needs parameters in addition to observations. A trained neural network might contain millions of weight values. They should not normally be provided again by the application on every inference call. Initializers allow the model to retain its parameters and constants, and the runtime can load and optimize them when it creates a session.

Initializers are not necessarily learned parameters. They can also contain manually chosen constants, shape vectors, calibration coefficients, or other fixed tensors. This lab has manually chosen weights and biases, not a trained model.

## 3. WHEN — When do we use initializers?

| Stage | Role of initializer |
|---|---|
| Training | Learn parameters in a training framework, such as PyTorch |
| Export | Store learned weights and other constants in the ONNX graph |
| Model loading | Deserialize or load referenced tensor data |
| Inference | Use stored values with new runtime inputs |
| Optimization | Enable constant folding or other optimizations where valid |
| Model editing | Replace parameter tensors and validate the modified model |

In normal inference, ONNX Runtime does not update the stored model weights. Training and inference are separate tasks.

## 4. WHERE — Where are initializers used?

| Robotics example | Runtime input | Possible initializer |
|---|---|---|
| Sensor calibration | Raw sensor samples | Calibration matrix or offset |
| Camera processing | Image tensor | Normalization constants |
| Linear prediction | Robot joint positions | Weight matrix and bias |
| Neural network | Observations | Learned layer weights |
| Tensor manipulation | Feature tensor | Fixed reshape dimensions (INT64) |

These are illustrative data-processing use cases, not robot controllers. Keep physical control and safety validation separate from model inference.

### Input, initializer, attribute and Constant node

| Concept | Representation | Example |
|---|---|---|
| Graph input | ValueInfoProto describes runtime value | `X: FLOAT [N,3]` |
| Initializer | TensorProto supplies stored data | `W: FLOAT [3,2]` |
| Node attribute | AttributeProto configures node | `alpha=0.1` in LeakyRelu |
| Constant node | NodeProto produces a constant value from an attribute | `Constant(value=B_tensor) -> B` |
| Intermediate | Named result of a node | `Z` |

The operator schema determines whether a parameter is an input or an attribute. W is a node input of MatMul even though it is not a public graph input. In IR >= 4, a top-level initializer that is not also a graph input is a constant. A matching graph input can have the initializer as its default value; the runtime may support overriding it. In this lab ONNX Runtime demonstrates that behavior on an in-memory variant.

## 5. HOW — Model mathematics

```text
        X [N,3]        W [3,2] (stored)
             \          /
                MatMul
                   |
                Z [N,2]    B [2] (stored)
                   |       /
                  Add ----
                   |
                Y [N,2]
```

Model: `Y = X @ W + B`.

```text
W = [[1, 2],
     [3, 4],
     [5, 6]]
B = [0.5, -1]
X = [[1, 2, 3],
     [4, 5, 6]]
```

For the first row:

```text
Z[0,0] = 1*1 + 2*3 + 3*5 = 22
Z[0,1] = 1*2 + 2*4 + 3*6 = 28
Y[0,0] = 22 + 0.5 = 22.5
Y[0,1] = 28 - 1 = 27
```

For the second row: Z is `[49,64]` and Y is `[49.5,63]`.

`MatMul` contracts the shared dimension of length 3. `Add` broadcasts B across N rows. Neither operation requires a custom attribute in this example. N is symbolic, allowing different batch sizes.

### 5.1 Create stored data in Python

Read `src/create_model.py`:

```python
import numpy as np
from onnx import helper as h, numpy_helper, TensorProto as T

W = numpy_helper.from_array(
    np.array([[1,2],[3,4],[5,6]], dtype=np.float32), name='W')
B = h.make_tensor('B', T.FLOAT, [2], [0.5, -1.0])
X = h.make_tensor_value_info('X', T.FLOAT, ['N', 3])
Y = h.make_tensor_value_info('Y', T.FLOAT, ['N', 2])
```

`from_array()` and `make_tensor()` produce tensors with actual values; `make_tensor_value_info()` describes a value without providing its data. `from_array()` normally serializes numerical data in `raw_data`; `make_tensor()` with its default `raw=False` uses type-specific fields such as `float_data` for FLOAT.

```python
nodes = [h.make_node('MatMul', ['X','W'], ['Z'], name='LinearNode'),
         h.make_node('Add', ['Z','B'], ['Y'], name='BiasNode')]
graph = h.make_graph(nodes, 'InitializerGraph', [X], [Y], initializer=[W,B])
```

The initializer names must match the node input names exactly. They are not added to the normal graph input list. The model is validated, shape-inferred and saved by `create_model.py` using opset 13 and IR 8.

### 5.2 Inspect the actual values

`make inspect` loads the model and iterates through `model.graph.initializer`. The NumPy helper decodes stored values from either serialization representation.

```python
import onnx
from onnx import numpy_helper
model = onnx.load('model/initializer.onnx')
for tensor in model.graph.initializer:
    print(tensor.name, list(tensor.dims), numpy_helper.to_array(tensor))
```

Expected baseline:

```text
Graph inputs: X FLOAT ['N', 3]
Graph outputs: Y FLOAT ['N', 2]
W: FLOAT [3, 2], 6 elements, 24 raw bytes
B: FLOAT [2], 2 elements, 8 raw bytes
Total initializer payload: 32 bytes
LinearNode: MatMul ['X', 'W'] -> ['Z']
BiasNode: Add ['Z', 'B'] -> ['Y']
```

Open the generated file in [Netron](https://netron.app/) to inspect W and B and follow their connections. Use a local Netron installation for sensitive models.

### 5.3 Python inference

```python
import numpy as np
import onnxruntime as ort
session = ort.InferenceSession('model/initializer.onnx', providers=['CPUExecutionProvider'])
X = np.array([[1,2,3],[4,5,6]], dtype=np.float32)
Y = session.run(['Y'], {'X': X})[0]
print(Y)
```

No W or B is passed in this call. `src/inference.py` checks the input interface, output type, shape and values, and runs additional experiments on temporary model copies. The original saved model is not modified by these experiments.

### 5.4 C++ inference

Read `src/main.cpp`. An `Ort::Session` loads the graph and its stored constants. The CPU tensor wraps a caller-owned contiguous buffer; keep the vector alive and do not resize it while the tensor is in use.

```cpp
// Inside a function with a loaded Ort::Session named session:
std::vector<float> x{1,2,3,4,5,6};
std::vector<int64_t> shape{2,3};
auto memory = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
auto input = Ort::Value::CreateTensor<float>(memory, x.data(), x.size(), shape.data(), shape.size());
const char* inputs[]{"X"};
const char* outputs[]{"Y"};
auto result = session.Run(Ort::RunOptions{nullptr}, inputs, &input, 1, outputs, 1);
```

The reference W and B in C++ are used **only to calculate independent expected results**. They are not passed to the runtime. The C++ lab verifies the baseline model across three batch sizes.

## 6. Build and run with the shared workspace

Place `initializer/` next to `common/`, `tensor/`, `operator/`, `node/`, `attribute/`, and `io/` under `robotics/onnx/`.

```bash
make setup      # shared robotics/.venvs/onnx
make generate   # model/initializer.onnx
make inspect    # read actual tensor data
make build      # shared CMake, C++17, ONNX Runtime SDK
make run        # Python and C++
make test       # CTest baseline C++ inference
```

Additional commands:

```bash
make run MODE=python
make run MODE=cpp
make build ONNXRUNTIME_ROOT=/path/to/onnxruntime
make help
make clean
```

`make clean` removes generated artifacts from this lab; regenerate before running again. The shared Python environment and SDK are not removed. If Python dependencies already exist, setup is optional. The SDK must provide the headers and native library; the Python wheel alone is not a complete C++ SDK.

Expected baseline numerical results in both languages (flattened row-major):

```text
Y [1,2]: 22.5 27
Y [2,2]: 22.5 27 49.5 63
Y [4,2]: 22.5 27 49.5 63 76.5 99 103.5 135
```

The Python lab also modifies B to `[10,20]` in memory. For N=2, the result is `[[32,48],[59,84]]`. The original session still returns the baseline. The Constant node variant must produce the same result as the original. The default/override variant accepts B as an optional override of its stored default. ONNX Runtime may log a warning that an overridable initializer cannot be treated as a constant for optimization; this is expected. The final negative test removes W and expects model validation to fail.

## 7. From training to initializer

The lab parameters are chosen by hand. A real model learns weights by fitting data to a loss function. The learned parameters are typically stored as initializers during ONNX export, but exporters may transform the graph or fold constants.

A minimal training illustration using NumPy least squares (not a neural-network training pipeline):

```python
import numpy as np
from onnx import numpy_helper
# Fit y = w*x + b from training samples.
x = np.array([0, 1, 2, 3], dtype=np.float64)
y = np.array([1, 3, 5, 7], dtype=np.float64)
design = np.column_stack([x, np.ones_like(x)])
w, b = np.linalg.lstsq(design, y, rcond=None)[0]
print(w, b)  # approximately 2, 1
W = numpy_helper.from_array(np.array([[w]], dtype=np.float32), name='W')
B = numpy_helper.from_array(np.array([b], dtype=np.float32), name='B')
```

These new parameters would require a separate model with X `[N,1]`, W `[1,1]`, B `[1]` and Y `[N,1]`. They are not replacements for this lab's parameters without changing the model interface. ONNX stores the result of training; it does not perform the fitting in this example.

## 8. EXPERIMENT — Practical exercises

Start from the original model for each exercise. Back up source files before manual edits. After an intentional valid model change, update the independent reference calculations in both languages (and relevant Python variant assumptions) or use a separate scratch program. A baseline verification failure is expected when the model changes but the reference does not.

| # | Experiment | Expected observation |
|---|---|---|
| 01 | Generate and inspect W and B | Actual data, shape, element type and payload size |
| 02 | Run baseline with N=1,2,4 | Same stored parameters, different batch sizes |
| 03 | Change X values only in a scratch inference script | New output without model regeneration |
| 04 | Read the automated modified-bias experiment | New session uses changed values; original session unchanged |
| 05 | Change W to all zeros, preserving shape/type | Output becomes B broadcast across rows |
| 06 | Replace B by zeros | Output equals X @ W |
| 07 | Remove W initializer with no replacement | Graph checker rejects undefined input |
| 08 | Rename W but not the consuming input | Graph checker rejects undefined input |
| 09 | Change W shape to [4,2] | MatMul shape incompatibility; full checking/shape inference or runtime rejects it |
| 10 | Use the automated Constant-node variant | Same values, different representation |
| 11 | Use the automated default/override variant | Feed B to override; omit B to use stored default |
| 12 | Compare TensorProto raw_data and float_data | Different serialization encodings, decoded numerical tensors |
| 13 | Fit a simple linear model as in section 7 | Training produces parameter values for a separate graph |
| 14 | Inspect graph in Netron and calculate outputs by hand | Understand parameter connectivity and broadcasting |

### Optional scratch exercise: change the bias on disk

Run from the lab root after `make generate`. This creates a separate file and leaves the original model unchanged.

```python
import numpy as np
import onnx
from onnx import numpy_helper
m = onnx.load('model/initializer.onnx')
for t in m.graph.initializer:
    if t.name == 'B':
        t.CopyFrom(numpy_helper.from_array(np.array([10,20], dtype=np.float32), name='B'))
onnx.checker.check_model(m, full_check=True)
onnx.save(m, 'model/initializer_modified.onnx')
```

Load the new file into a new session to see the updated predictions. An existing session is not automatically refreshed by changes to the file.

## 9. VERIFY — Knowledge check

Try answering before reading the key.

1. Where are dense initializers stored in an ONNX graph?
2. Does `ValueInfoProto` store actual numerical tensor values?
3. Why is W a node input but not a public graph input in this lab?
4. What are the shapes of W and B? What is their combined raw FLOAT32 payload?
5. Calculate Y for X = `[[1,2,3]]`.
6. What happens when W is all zeros?
7. What happens if W is removed and nothing else defines that value?
8. How does a Constant node differ from an initializer?
9. How can B become a default runtime input?
10. Does running ONNX inference train W or B?

<details>
<summary>Answer key</summary>

1. `GraphProto.initializer` contains named `TensorProto` values.
2. No. It describes name, type and shape.
3. MatMul consumes W by name, but the graph supplies its value from the initializer list.
4. W `[3,2]`, B `[2]`; (6+2)*4 = 32 bytes of raw data.
5. `[[22.5,27]]`.
6. Y is B broadcast across each batch row.
7. Validation fails because a required node input has no definition.
8. A Constant node produces a value from a stored attribute; an initializer defines the value directly in the graph.
9. Add B to the top-level graph input list with compatible type and shape, while retaining its initializer. A supporting runtime can accept an override.
10. No, ordinary inference uses the stored parameters without training them.

</details>

## 10. Mastery checklist

- [ ] Explain what, why, when, where and how of initializers.
- [ ] Distinguish TensorProto, ValueInfoProto and AttributeProto.
- [ ] Create and decode stored tensors using both ONNX helper APIs.
- [ ] Explain node input vs graph input vs initializer.
- [ ] Calculate `X @ W + B` manually.
- [ ] Calculate raw parameter memory and distinguish it from file size.
- [ ] Explain parameter learning vs inference.
- [ ] Explain constant initializer vs Constant node vs overridable initializer.
- [ ] Inspect the model and follow producer/consumer names.
- [ ] Execute Python and C++ and verify the baseline and variants.
- [ ] Understand why changing a file does not change an existing session.

## 11. References and design decisions

- [ONNX IR specification — Graphs](https://onnx.ai/onnx/repo-docs/IR.html)
- [ONNX helper API](https://onnx.ai/onnx/api/helper.html)
- [ONNX NumPy helper](https://onnx.ai/onnx/api/numpy_helper.html)
- [ONNX operators](https://onnx.ai/onnx/operators/)
- [ONNX Runtime Python API](https://onnxruntime.ai/docs/api/python/api_summary.html)

This lab uses CPU execution, C++17, opset 13 and IR 8 to match earlier labs. It reuses the shared workspace unchanged. Model files are generated on your machine. Python syntax and independent NumPy/C++ reference calculations were verified; the full ONNX and native-runtime paths need local execution if those libraries are unavailable in the test environment.

**Next lesson: Graph — assemble connected nodes, inputs, outputs, initializers and intermediate values into a complete computational graph.**
