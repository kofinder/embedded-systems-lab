<!-- Phase 04 | Folder: 04_attribute | Model: attribute.onnx -->

# Lesson 04 — ONNX Attribute

**Goal:** Understand WHAT, WHY, WHEN, WHERE and HOW attributes configure nodes; predict results, inspect the serialized configuration, and verify Python and C++ inference.

Prerequisites: Tensor, Operator and Node labs. This project uses `../common/project.mk`, `../common/project.cmake`, `robotics/.venvs/onnx` and `robotics/third_party/onnxruntime`. It does not duplicate shared scripts.

## 1. WHAT — Definition

An `AttributeProto` is a named configuration parameter stored in `NodeProto.attribute`. A node invokes an operator, and its attributes are interpreted according to that operator's schema and imported opset.

```text
ModelProto
└── GraphProto
    ├── input / output: ValueInfoProto
    ├── initializer: TensorProto
    └── node: NodeProto
        ├── name, op_type, domain
        ├── input / output: value names
        └── attribute: AttributeProto
            ├── name
            ├── type
            └── typed value (e.g. f, i, ints, s, t)
```

Attribute types include FLOAT, INT, STRING, TENSOR, GRAPH and repeated types such as FLOATS, INTS and STRINGS. Operators specify permitted types and names. An attribute is not always a scalar; a tensor-valued attribute is also possible (e.g. Constant's `value`). A Boolean-like flag such as `keepdims` is encoded as INT 0 or 1.

## 2. WHY — Configure reusable operations

Two nodes can share an operator but differ in configuration. For LeakyRelu, negative values are multiplied by alpha while nonnegative values are unchanged. For X = -6, alpha=0.1 gives -0.6, alpha=0.5 gives -3. This changes the computation without inventing a new operator.

## 3. WHEN — Typical uses

| Attribute | Operator | Use |
|---|---|---|
| alpha | LeakyRelu | Negative activation slope |
| axis | Softmax | Dimension normalized |
| perm | Transpose | Reorder image axes |
| keepdims | ReduceSum | Preserve reduced dimension as length 1 |
| kernel_shape | MaxPool | Spatial window size |
| strides | MaxPool | Window movement |
| pads | MaxPool | Padding at each spatial boundary |

Robotics examples: transpose camera HWC data to CHW with perm=[2,0,1]; apply pooling to image features; aggregate sensor windows without losing a batch dimension; normalize class scores along the class axis. These are examples of model computations, not a complete robot controller.

## 4. WHERE — Attribute versus tensor input

| Concept | Stored where | Runtime behavior |
|---|---|---|
| Graph input | Graph value specification | Application supplies values |
| Initializer | Graph tensor data | Usually fixed; may be overridable if also a graph input |
| Attribute | Node | Fixed for a normal inference session |

A node input names a value. An attribute is not a named graph edge. `ReduceSum` at opset 13 takes `axes` as an INT64 tensor input but `keepdims` as an INT attribute. At earlier opsets the schema differs. Never guess from the parameter name. Check the operator version.

## 5. HOW — Python authoring API

```python
from onnx import helper as h, AttributeProto

node = h.make_node('LeakyRelu', ['X'], ['Y'], name='Activation', alpha=0.2)
a = node.attribute[0]
print(a.name, AttributeProto.AttributeType.Name(a.type), h.get_attribute_value(a))

# Equivalent explicit construction. Do not add a duplicate alpha attribute.
other = h.make_node('LeakyRelu', ['X'], ['Y'], name='Activation')
other.attribute.append(h.make_attribute('alpha', 0.2))
```

`get_attribute_value` returns the typed value; floats may show float32 rounding. Attribute order is not a semantic interface. Inspect by name. To modify a node, replace the attribute instead of appending a second attribute of the same name. For example:

```python
for a in node.attribute:
    if a.name == 'alpha':
        a.CopyFrom(h.make_attribute('alpha', 0.5))
```

This changes the in-memory node only. To persist changes, update the model, validate it, save it and create a new runtime session. If a shape-changing attribute is edited, also update affected value specifications or re-infer shapes with stale metadata removed. Update the independent reference calculations when changing intended behavior.

An omitted attribute can have a schema default. For LeakyRelu at opset 13 (schema version 6), omitted alpha means 0.01, not zero. Some optional attributes have context-dependent behavior rather than a literal default field (for example, Transpose reverses axes when perm is omitted). Use `onnx.defs.get_schema(op_type, imported_version, domain)` to inspect the actual schema. The imported opset version is not necessarily the individual schema version.

## 6. Model design — 10 independent branches

Model `model/attribute.onnx`, graph `AttributeGraph`, IR 8, default-domain opset 13. All input and output values are FLOAT32. The two ReduceSum nodes share an INT64 initializer `axes=[1]`.

```text
X [2,3] ─┬─ LeakyRelu (alpha omitted) → L_default
         ├─ LeakyRelu (alpha=0.2)    → L_custom
         ├─ Softmax (axis=1)         → S_rows
         ├─ Softmax (axis=0)         → S_cols
         ├─ Transpose (perm=0,1)     → T_same
         ├─ Transpose (perm=1,0)     → T_swap
axes ────┼─ ReduceSum (keepdims=1)   → R_keep
         └─ ReduceSum (keepdims=0)   → R_drop
P [1,1,3,4] ─┬─ MaxPool (stride=1, no padding) → P_slide
             └─ MaxPool (stride=2, bottom pad) → P_stride
```

Use `X=[[-2,0,2],[3,-4,6]]` and `P` as the NCHW image with rows `[1,2,3,4]`, `[5,6,7,8]`, `[9,10,11,12]`.

| Output | Shape | Expected values (row-major) |
|---|---|---|
| L_default | [2,3] | -0.02,0,2,3,-0.04,6 |
| L_custom | [2,3] | -0.4,0,2,3,-0.8,6 |
| S_rows | [2,3] | 0.015876,0.117310,0.866813,0.047424,0.000043,0.952533 |
| S_cols | [2,3] | 0.006693,0.982014,0.017986,0.993307,0.017986,0.982014 |
| T_same | [2,3] | -2,0,2,3,-4,6 |
| T_swap | [3,2] | -2,3,0,-4,2,6 |
| R_keep | [2,1] | 0,5 |
| R_drop | [2] | 0,5 |
| P_slide | [1,1,2,3] | 6,7,8,10,11,12 |
| P_stride | [1,1,2,2] | 6,8,10,12 |

### Softmax axis

Softmax uses exp(x)/sum(exp(x)) along the selected axis. Subtract the maximum first for numerical stability. At opset 13, axis=1 normalizes each row of this matrix; axis=0 normalizes each column. The shape stays the same.

### Transpose and ReduceSum

`perm[i]` tells which input axis becomes output axis i. `[0,1]` preserves the matrix; `[1,0]` swaps rows and columns. ReduceSum along axis 1 produces row sums 0 and 5. `keepdims=1` retains a length-1 column dimension, while 0 removes it. Same values, different shapes.

### MaxPool — kernel, stride and padding

Both nodes use a 2x2 window. For stride 1, the first window covers `[[1,2],[5,6]]` and yields 6. Move one column to get 7. For stride 2, move two columns to get 8. The strided branch pads one row at the bottom to allow a second output row. Pads order for 2D NCHW is `[top,left,bottom,right]`; padded elements must not win the maximum (not zero padding in the reference).

For dilation 1 and floor mode, output length = floor((input length + begin pad + end pad - kernel length)/stride)+1. The sliding branch is 2x3, strided is 2x2. The second test negates both inputs to check negative padding behavior: strided pool yields `[-1,-3,-9,-11]`.

## 7. Build and run

From `robotics/onnx/04_attribute`:

```bash
make setup                 # optional if shared dependencies already installed
make generate
make inspect
make build
make run
make test
```

`make run MODE=python` and `make run MODE=cpp` run separately. `make clean` uses existing shared cleanup. SDK override: `make build ONNXRUNTIME_ROOT=/path/to/sdk`.

- `create_model.py`: declares nodes and attributes, validates, infers shapes and saves.
- `inspect_model.py`: prints node properties, attribute types, explicit values, schema defaults and initializer data.
- `inference.py`: evaluates all ten outputs against NumPy references for two input cases.
- `main.cpp`: builds native CPU tensors and verifies names, output shapes, types and numbers against independent C++ calculations (using requested output names).

Open `model/attribute.onnx` with https://netron.app/ to inspect attributes. ORT does not provide a general serialized node attribute inspector through its inference session; use the ONNX model API or Netron for that task.

Reference-only tests, without ONNX Runtime:

```bash
../../.venvs/onnx/bin/python src/inference.py --reference-only
g++ -std=c++17 -DREFERENCE_ONLY src/main.cpp -o /tmp/attribute_ref
/tmp/attribute_ref
```

## 8. EXPERIMENT — Predict, modify, inspect, verify

Back up source first. Restore original after each experiment. Regenerate the model after changes to its definition; update both independent references and output shape specifications when intended results change. A verification failure is expected if the model changes but the reference does not.

| # | Change | Predict and verify |
|---|---|---|
| 1 | Run default project | Compare all ten outputs with the table |
| 2 | Change X values in inference only | Attribute stays fixed, values change |
| 3 | Change alpha=0.2 to 0.5 | Negative X multiplied by 0.5 |
| 4 | Omit custom alpha | Uses default 0.01 |
| 5 | Use axis=-1 instead of axis=1 | Same Softmax for rank 2 |
| 6 | Use axis=2 for rank-2 Softmax | Invalid axis; checker shape inference or runtime rejects |
| 7 | Change perm to [1,0] in T_same | Output shape changes to [3,2] |
| 8 | Toggle keepdims in R_keep | Output rank changes from 2 to 1 |
| 9 | Change P_slide strides to [2,2], keep pads zero | Output [1,1,1,2], values 6,8 |
| 10 | Remove bottom padding in P_stride | Output [1,1,1,2] rather than [1,1,2,2] |
| 11 | Change kernel_shape to [1,2] in P_slide | Output [1,1,3,3] |
| 12 | Add axes as attribute to ReduceSum-13 | Invalid schema; use INT64 input instead |

## 9. VERIFY — Knowledge check

Try answering before looking below.

1. What is the difference between an operator and an attribute?
2. Where is an attribute serialized?
3. Can alpha change through a normal session.run input feed?
4. What is LeakyRelu's default alpha here?
5. Which axis makes each row of a rank-2 tensor sum to one after Softmax?
6. What is the shape after transposing [2,3] with perm=[1,0]?
7. What does keepdims=1 do to a reduced dimension?
8. In ReduceSum-13, is axes an attribute or a tensor input?
9. What does stride control in MaxPool?
10. Why must padded values not act like zeros when all valid pixels are negative?

Answers: 1. Computation definition versus configuration. 2. NodeProto.attribute as AttributeProto. 3. No, modify model/recreate session. 4. 0.01. 5. Axis 1 (or -1). 6. [3,2]. 7. Retains the dimension with length 1. 8. Tensor input. 9. Window displacement. 10. Zero could incorrectly become the maximum.

## 10. Mastery checklist

- [ ] Explain WHAT, WHY, WHEN, WHERE, HOW without copying code.
- [ ] Distinguish attributes, runtime inputs and initializers.
- [ ] Read an operator schema for a selected opset.
- [ ] Understand explicit and default attribute values.
- [ ] Predict numerical and shape effects for each branch.
- [ ] Modify attributes, validate and regenerate the model.
- [ ] Explain why attributes cannot be fed like normal graph inputs.
- [ ] Verify actual Python and C++ inference on your machine.

Next: Lesson 05 — IO (graph inputs/outputs, node ports, fixed/dynamic shape contracts and runtime feeds).

## Official references

- https://onnx.ai/onnx/api/helper.html
- https://onnx.ai/onnx/repo-docs/IR.html
- https://onnx.ai/onnx/operators/onnx__LeakyRelu.html
- https://onnx.ai/onnx/operators/onnx__Softmax.html
- https://onnx.ai/onnx/operators/onnx__Transpose.html
- https://onnx.ai/onnx/operators/onnx__ReduceSum.html
- https://onnx.ai/onnx/operators/onnx__MaxPool.html
