<!-- Phase 02 | Folder: 02_operator | Model: operator.onnx -->

# ONNX Learning Lab 02 — Operator

**Prerequisite:** [Lab 01 — Tensor](../tensor/README.md).  
**Goal:** Understand how ONNX operators transform tensors, how to read an operator schema, and how to verify computations in Python and C++.

This lab uses the shared infrastructure in `../common/`. No additional virtual environment, shell scripts, or third-party libraries are needed beyond the Tensor lab dependencies.

## 1. WHAT — What is an operator?

An ONNX operator specifies a computation on one or more input values, producing one or more output values. Examples include addition, matrix multiplication, activation, reduction and shape manipulation. Most values in this lab are tensors.

```text
Input tensors                 Operation                 Output tensor
A = [1, 2, 3] -------------> +---------+
                              |   Add   | -------------> Y = [5, 7, 9]
B = [4, 5, 6] -------------> +---------+
```

| Concept | Meaning | Example |
|---|---|---|
| Tensor | Data, shape, element type | FLOAT [2, 3] |
| Operator | Specification of a computation | Add |
| Node | Instance of an operator in a graph | AddNode |
| Attribute | Operator-specific configuration | Softmax axis=1 |
| Input | Value consumed by the operator | A, B |
| Output | Value produced by the operator | add |
| Kernel | Implementation of an operation in a runtime | CPU/GPU Add implementation |

An operator is similar to a function specification. A node is similar to a call to that function. The runtime supplies the implementation. ONNX itself describes the computation; it is not the execution engine.

### Operator schema

An operator schema defines its name, domain, version, allowed inputs and outputs, element type constraints, and attributes. Some schemas also supply shape-inference rules or a function body. Not every operator accepts every tensor type or shape.

```python
from onnx import defs

schema = defs.get_schema('Add', 13, '')
print(schema.name)
print(schema.since_version)
print([(p.name, p.type_str) for p in schema.inputs])
print([(p.name, p.type_str) for p in schema.outputs])
print([(t.type_param_str, list(t.allowed_type_strs))
       for t in schema.type_constraints])
print(list(schema.attributes))
```

The empty domain denotes the standard ONNX operator domain (`ai.onnx`). The model imports opset 13 in this lab. The schema selected for each operator is the latest applicable version at or below 13, not necessarily version 13 itself. Opset is separate from the ONNX IR version, which describes the model representation.

## 2. WHY — Why do AI models need operators?

Tensors alone represent data. Operators turn that data into useful results. A neural network consists of computations such as matrix multiplication, addition and nonlinear activation, often with stored parameters learned during training.

```text
Sensor data -> Tensor -> Operators -> Output tensor -> Application logic
```

An operator may change values, shape, type or the number of elements. It may preserve any of those properties depending on its schema and inputs. A standard schema lets compatible runtimes agree on the meaning of a model without the original training framework.

## 3. WHEN — When do we use operators?

| Stage | Example operators | Purpose |
|---|---|---|
| Preprocessing | Sub, Div, Cast, Transpose | Normalize or reorganize input data |
| Linear layers | MatMul, Add, Gemm | Calculate weighted combinations |
| Activation | Relu, Sigmoid | Nonlinear transformation |
| Classification | Softmax | Normalize scores over a chosen axis |
| Feature extraction | Conv, MaxPool | Extract or downsample features |
| Shape handling | Reshape, Transpose | Reinterpret or permute dimensions |
| Aggregation | ReduceSum, ReduceMean | Summarize values along dimensions |
| Postprocessing | ArgMax, Gather | Select results or extract values |

Preprocessing and postprocessing can also be implemented outside the ONNX graph. Only use a particular operator when its semantics fit the task. Conv, MaxPool, Cast, Gemm, ReduceMean, ArgMax and Gather are future exploration topics, not implemented in this lab.

## 4. WHERE — Where do operators exist?

In an ONNX model, a `NodeProto` references its operator by `op_type` and `domain`. The graph stores the nodes, values and initializers. The model imports the opset that determines which schema applies. ONNX Runtime resolves and executes the computations using available execution providers.

```python
from onnx import helper

node = helper.make_node(
    'Add', inputs=['A', 'B'], outputs=['add'], name='AddNode'
)
print(node)
```

Notice that `inputs` and `outputs` contain names of graph values, not the numerical values themselves. The `name` identifies this particular node; the `op_type` identifies the computation.

For example, a robot controller could use a weighted combination of sensor features via MatMul, a row sum for aggregation, and a Transpose to adapt a camera layout. These are illustrative mathematical building blocks, not a validated robot control policy. A real controller must separately handle units, calibration, timing, constraints and safety.

## 5. HOW — Understand the 11 operators

All examples use these two FLOAT32 inputs:

```text
A = [[-2,  0, 2],      shape [2, 3], rank 2
     [ 3, -4, 6]]
B = [1, 2, 3]          shape [3], rank 1
```

The lab builds one graph with 11 independent branches. Every branch reads A, or A and B, plus any required configuration. The branches are not a sequential neural network.

### 5.1 Broadcasting — understand before Add, Sub, Mul, Div

Broadcasting matches dimensions starting from the last axis. Two dimensions are compatible if they are equal or one is 1. Missing leading dimensions behave as 1 for this comparison.

```text
A shape: [2, 3]
B shape:    [3]  -> conceptually [1, 3] -> [2, 3]
Y shape: [2, 3]

A = [[-2,  0, 2],     B behaves like [[1, 2, 3],
     [ 3, -4, 6]]                     [1, 2, 3]]
```

Broadcasting does not require physically duplicating B. These elementwise operators use multidirectional broadcasting. Shape [2,3] and [2] are incompatible; shape [2,3] and [2,1] are compatible. A fixed model input still must match its own declared shape, even if a different shape would be mathematically broadcastable.

### 5.2 Add, Sub, Mul, Div — elementwise arithmetic

| Operator | Formula at (r,c) | Result shape | Use |
|---|---|---|---|
| Add | A[r,c] + B[c] | [2,3] | Add a bias or offset |
| Sub | A[r,c] - B[c] | [2,3] | Remove an offset |
| Mul | A[r,c] * B[c] | [2,3] | Scale features |
| Div | A[r,c] / B[c] | [2,3] | Normalize features |

Expected results:

```text
Add = [[-1,  2, 5],    Sub = [[-3, -2, -1],
       [ 4, -2, 9]]           [ 2, -6,  3]]

Mul = [[-2,  0,  6],   Div = [[-2,  0, 0.666667],
       [ 3, -8, 18]]          [ 3, -2, 2       ]]
```

This lab uses nonzero B values to avoid division by zero. Integer division semantics differ from floating-point division.

### 5.3 MatMul — linear algebra

Unlike Mul, MatMul combines products by summing over a shared dimension. For A [2,3] and B [3], it calculates one dot product per row.

```text
row 0: -2*1 + 0*2 + 2*3  = 4
row 1:  3*1 - 4*2 + 6*3  = 13
MatMul = [4, 13], shape [2]
```

For matrices A [M,K] and B [K,N], the result is [M,N]. MatMul also supports vector and batched cases under its schema. Do not confuse `a * b` (elementwise) with `a @ b` (matrix multiplication in NumPy).

### 5.4 Relu — nonlinear activation

`Relu(x) = max(0, x)` elementwise.

```text
Relu = [[0, 0, 2],
        [3, 0, 6]]  shape [2,3]
```

Negative values become zero; positive values remain unchanged. Used as a nonlinear activation in neural networks.

### 5.5 Sigmoid — bounded activation

`Sigmoid(x) = 1 / (1 + exp(-x))` elementwise. For finite real x the mathematical output is between 0 and 1; floating-point implementations may round to endpoints. Each value is transformed independently.

```text
Sigmoid(-2) ≈ 0.119203
Sigmoid( 0) = 0.5
Sigmoid( 2) ≈ 0.880797
```

Output shape [2,3]. Sigmoid can transform binary classification logits, but its output is not necessarily a calibrated probability.

### 5.6 Softmax — normalization across an axis

At opset 13, `Softmax(A, axis=1)` normalizes each row of A. For each row, subtract its maximum m for numerical stability, exponentiate and divide by the row sum of exponentials:

`Y[r,c] = exp(A[r,c] - m) / sum_c(exp(A[r,c] - m))`

```text
Softmax row 0 ≈ [0.015876, 0.117310, 0.866813]
Softmax row 1 ≈ [0.047424, 0.000043, 0.952533]
```

Each row sums to approximately 1. Output shape [2,3]. Softmax operates across values on an axis; Sigmoid treats values independently. Softmax is commonly used for mutually exclusive classification scores, but it does not guarantee calibration.

### 5.7 Reshape — reinterpret the shape

`Reshape(A, new_shape)` with INT64 shape tensor `[3,2]` keeps the logical row-major element order and changes the shape.

```text
A flattened: [-2, 0, 2, 3, -4, 6]
Reshape = [[-2, 0],
           [ 2, 3],
           [-4, 6]]  shape [3,2]
```

The number of elements must remain 6. A single `-1` can request dimension inference. At opset 13, a zero in the new shape copies the corresponding input dimension. The shape is a second tensor input, not an attribute in this opset.

### 5.8 Transpose — permute the axes

`Transpose(A, perm=[1,0])` swaps axes 0 and 1. Unlike Reshape, it changes the mapping of element positions.

```text
Transpose = [[-2,  3],
             [ 0, -4],
             [ 2,  6]]  shape [3,2]
```

Both Transpose and Reshape produce shape [3,2] in this lab, but their values are arranged differently. For a camera tensor with HWC layout, `perm=[2,0,1]` converts to CHW (it does not normalize pixel values or change color channel order).

### 5.9 ReduceSum — aggregation

`ReduceSum(A, axes=[1], keepdims=0)` sums across columns, yielding one value per row.

```text
ReduceSum = [-2+0+2, 3-4+6] = [0,5]  shape [2]
```

`keepdims=1` would produce shape [2,1]. At opset 13, axes is an optional INT64 tensor input and `keepdims` is an attribute. Older opsets use different schemas, so always check your model opset.

## 6. Project layout and code walkthrough

```text
onnx/
├── common/                 # Existing shared infrastructure (unchanged)
└── 02_operator/
    ├── Makefile            # Includes ../common/project.mk
    ├── CMakeLists.txt      # Includes ../common/project.cmake
    ├── README.md
    ├── model/
    │   └── operator.onnx   # Generated by make generate
    └── src/
        ├── create_model.py
        ├── inspect_model.py
        ├── inference.py
        └── main.cpp
```

- `create_model.py`: Defines A and B, uses `make_node` to create 11 nodes, declares output shapes, stores shape and axes constants as initializers, assembles and validates the model, then saves it. Read each `add_demo` call and predict its output shape.
- `inspect_model.py`: Prints graph inputs, initializers, each node's type and connections, attributes, formal operator schema and type constraints, and graph output specs. This separates node properties from operator schema definitions.
- `inference.py`: Provides real input tensors, runs ONNX Runtime CPU inference, calculates an independent NumPy reference, and checks dtype, shape and numerical agreement for two input cases.
- `main.cpp`: Wraps contiguous arrays in `Ort::Value`, executes the same model, calculates independent C++ reference results, and checks every output. Input buffers remain alive during inference. A mismatch returns nonzero so CTest fails.

The graph has two runtime inputs, eleven nodes and eleven graph outputs. The `new_shape` and `axes` initializers contain INT64 data used as inputs to Reshape and ReduceSum. No training is required for this educational graph.

## 7. Run the lab

From `robotics/onnx/02_operator/`:

```bash
make help
make setup       # Reuses robotics/.venvs/onnx
make generate    # Creates model/operator.onnx
make inspect     # Prints schema and graph details
make run MODE=python
make build       # Requires the native ONNX Runtime SDK
make run MODE=cpp
make test        # CTest runs the C++ inference executable
```

`make run` runs both Python and C++ after the model is generated and the executable is built. Expected final message for each: `All 11 operators passed on both input cases.`

If the C++ SDK is not in `robotics/third_party/onnxruntime`, run `make build ONNXRUNTIME_ROOT=/path/to/sdk`. If the Python environment has another location, set `ONNX_PYTHON` to its Python executable. Inspect the model visually with [Netron](https://netron.app/) if useful.

`make clean` removes generated models, build outputs and caches in this lab; regenerate before running again.

## 8. EXPERIMENT — Learn by changing the project

Use `make run MODE=python` for quick feedback. For experiments that change the model interface or expected outputs, update the corresponding Python and C++ reference code before running the full tests again. Restore the original configuration after each experiment.

| Experiment | Change | Predict / verify |
|---|---|---|
| 01 | Change A values only (same shape/type) | All outputs update; no regeneration needed |
| 02 | Compare Mul and MatMul | Different values and shapes |
| 03 | Change B to [2] in inference only | Runtime input shape mismatch |
| 04 | Change A dtype to float64 in inference only | Runtime type mismatch |
| 05 | Change Softmax axis to 0; regenerate; update reference axis | Columns sum to 1 instead of rows |
| 06 | Compare Reshape vs Transpose | Same shape, different element ordering |
| 07 | Change new_shape to [4,2]; regenerate | Invalid reshape; full validation should reject if inferred, otherwise runtime rejects |
| 08 | Change ReduceSum keepdims to 1; output spec [2,1]; update references | Values unchanged, rank changes |
| 09 | Inspect Add schema with version 13 and 14 | Observe allowed-type differences |
| 10 | Add a second Add node using the existing Add operator | Same operator, different node instance |

For experiment 07, do not change output shape to hide the mismatch: six input elements cannot become eight. Static checking and runtime validation catch different classes of errors.

### Practice in NumPy before editing ONNX

```python
import numpy as np

a = np.array([[-2, 0, 2], [3, -4, 6]], dtype=np.float32)
b = np.array([1, 2, 3], dtype=np.float32)

print(a * b)             # elementwise multiplication
print(a @ b)             # matrix-vector multiplication
print(a.reshape(3, 2))   # preserve element order
print(a.T)               # swap axes
print(a.sum(axis=1))      # reduce columns
```

## 9. VERIFY — Knowledge check

Try answering before revealing the solutions.

1. Is `AddNode` the operator or a node instance?
2. Why can [2,3] and [3] be added together?
3. What is the difference between Mul and MatMul? Calculate both for the first row of A and B.
4. Why is the shape for MatMul [2] in this model?
5. What happens to a negative input with Relu?
6. How does Softmax differ from Sigmoid?
7. Why do Reshape and Transpose have different results in this lab?
8. What is the difference between the Reshape `new_shape` input and the Softmax `axis` attribute?
9. What does `keepdims=0` do in ReduceSum?
10. What does the imported opset version determine?

<details>
<summary>Answers</summary>

1. A node instance that references the Add operator.
2. The last dimensions match (3); B has an implicit leading dimension of 1 for broadcasting.
3. Mul produces [-2,0,6] for the first row. MatMul sums the products to 4.
4. A has two rows, and B is a vector of length three. One dot product is returned for each row.
5. It becomes zero.
6. Sigmoid transforms each value independently; Softmax normalizes values together along a chosen axis.
7. Reshape preserves logical element order; Transpose changes axis order and therefore index mapping.
8. `new_shape` is a named INT64 tensor value consumed by the node. `axis` is fixed node configuration in this schema.
9. It removes the reduced axis from the result shape.
10. It determines which operator schema versions apply for that domain.

</details>

## 10. Mastery checklist

- [ ] Explain what an operator is and why a model needs operators.
- [ ] Distinguish operator schema, node instance and runtime kernel.
- [ ] Read input/output type and shape requirements.
- [ ] Predict compatible broadcasting shapes.
- [ ] Calculate Add, Sub, Mul, Div and MatMul manually.
- [ ] Explain Relu, Sigmoid and Softmax and their differences.
- [ ] Predict Reshape, Transpose and ReduceSum output shapes and values.
- [ ] Distinguish an attribute from an initializer used as a tensor input.
- [ ] Explain what an opset is and how to look up an operator schema.
- [ ] Run Python and C++ inference and verify all results.
- [ ] Complete the experiments, explain errors and restore the original lab.

## References

- [ONNX operator reference](https://onnx.ai/onnx/operators/)
- [ONNX concepts](https://onnx.ai/onnx/intro/concepts.html)
- [Broadcasting in ONNX](https://onnx.ai/onnx/repo-docs/Broadcasting.html)
- [MatMul](https://onnx.ai/onnx/operators/onnx__MatMul.html), [Softmax](https://onnx.ai/onnx/operators/onnx__Softmax.html)
- [Reshape](https://onnx.ai/onnx/operators/onnx__Reshape.html), [Transpose](https://onnx.ai/onnx/operators/onnx__Transpose.html), [ReduceSum](https://onnx.ai/onnx/operators/onnx__ReduceSum.html)
- [ONNX Runtime](https://onnxruntime.ai/docs/)

**Next lab: Node** — understand how instances of operators are named, configured, connected, and combined into a computational graph.
