<!-- Phase 03 | Folder: 03_node | Model: node.onnx -->

# ONNX Learning Lab 03 — Node

Tensor represents data; Operator defines computation; Node applies computation to named values.

Prerequisites: Tensor and Operator labs. This lab uses the existing `../common/` infrastructure, `robotics/.venvs/onnx` Python environment and ONNX Runtime C++ SDK. No new virtual environment or local scripts are required.

## 1. WHAT — What is a Node?

A node represents one invocation of an operator (or model-local function). The operator defines the computation and its schema; the node binds that computation to particular named inputs and outputs. `NodeProto` is its serialized representation, not the actual inference data buffer.

| Concept | Example | Responsibility |
|---|---|---|
| Tensor | X, shape [2,3] | Data |
| Operator | Add | Computation definition |
| Node | AddOffsetNode | Operator invocation |
| Value name | Z | Data connection |
| Graph | NodeGraph | Organize dependencies |
| Model | node.onnx | Store graph and metadata |
| Runtime | ONNX Runtime | Execute the computation |

```python
from onnx import helper
node = helper.make_node('Add', ['X', 'B'], ['Z'],
                        name='AddOffsetNode',
                        doc_string='Add offset to input.')
print(node)
```

| NodeProto field | Meaning |
|---|---|
| name | Optional descriptive name; not a data connection |
| op_type | Operator name |
| domain | Operator namespace; empty means standard ONNX domain |
| input | Ordered input value names |
| output | Ordered output value names |
| attribute | Operator-specific static configuration |
| doc_string | Optional explanation |

The helper takes `inputs` and `outputs`, while protobuf fields are `node.input` and `node.output`. Port order matters: Sub(A,B) differs from Sub(B,A). Domain, operator name and imported opset identify the operator schema. A node itself has no individual opset version field.

## 2. WHY — Why use Nodes?

Models combine many operations. Nodes express them as smaller computations with explicit dependencies, making models inspectable, portable and amenable to optimization. A runtime may fuse or eliminate nodes; the saved graph does not require a separate hardware kernel for every node. Multiple nodes can use the same operator without defining new operators.

## 3. WHEN — When do we use Nodes?

Use nodes when manually constructing models, exporting trained models, inspecting computation, debugging incompatible operations or transforming graphs. An exporter normally creates nodes for you; manual authoring is useful for learning and specialized transformations.

Robotics examples: Add applies sensor offsets, Mul scales data, MatMul computes linear transformations, Transpose rearranges camera axes and Relu performs neural activation. These are building blocks, not complete robot controllers or safety algorithms.

## 4. WHERE — Where do Nodes live?

```text
ModelProto
  GraphProto
    input: X, B             (ValueInfoProto)
    node: n1, n2, n3, n4    (NodeProto)
    value_info: Z, M, R     (inferred type/shape metadata)
    output: Y               (ValueInfoProto)
    initializer: none       (TensorProto when present)
```

In this flat graph, input names refer to graph inputs, initializers or earlier node outputs. Each produced value has a unique definition, but it may have multiple consumers (fan-out). Nodes in serialized ONNX must be topologically ordered: producers precede consumers. Cycles in graph data dependencies are invalid. ONNX control-flow operators are outside this lesson.

## 5. HOW — Build the model

We reuse the same numbers from the Operator lab, now connecting operations rather than running independent branches.

```text
X = [[-2,  0, 2],     B = [1, 2, 3]
     [ 3, -4, 6]]

X, B --> AddOffsetNode (Add) --> Z --+--> ScaleNode (Mul) <-- B
                                    |          |
                                    |          M
                                    |          |
                                    +-----> MergeNode (Add)
                                               |
                                               R
                                               |
                                         ActivationNode (Relu)
                                               |
                                               Y
```

| Node name | Operator | Ordered input values | Output |
|---|---|---|---|
| AddOffsetNode | Add | X, B | Z |
| ScaleNode | Mul | Z, B | M |
| MergeNode | Add | M, Z | R |
| ActivationNode | Relu | R | Y |

X is FLOAT32 [2,3], B is FLOAT32 [3]. All produced tensors have shape [2,3]. Broadcasting aligns B with the last dimension. No initializers or explicit attributes are needed in this example.

### Calculate by hand

```text
Z = X + B      M = Z * B      R = M + Z       Y = max(R, 0)
[[-1,  2, 5],  [[-1,  4,15],  [[-2,  6,20],  [[0,6,20],
 [ 4, -2, 9]]   [ 4, -4,27]]   [ 8, -6,36]]   [8,0,36]]
```

Z has two consumers: ScaleNode and MergeNode. B also has two consumers. Only Y is a public output. Z, M and R are intermediate values. Shape inference records their type and shape, not actual numeric values.

### Read create_model.py

1. Describe X, B and Y using `make_tensor_value_info()`.
2. Create four NodeProto objects using `make_node()`.
3. Connect nodes by matching value names, not node names.
4. Assemble nodes in dependency order using `make_graph()`.
5. Create a model using opset 13 and IR 8.
6. Validate, infer shapes, validate again and save `model/node.onnx`.

The checker validates model structure; it does not prove numerical correctness.

### Read inspect_model.py

Inspect input/output metadata, intermediate metadata and node fields. The script builds a producer/consumer map. Look for this line:

```text
Z: 1: AddOffsetNode -> 2: ScaleNode input[0], 3: MergeNode input[1]
```

The labels are descriptive; Z is the actual edge name.

### Read inference.py

The original model exposes only Y. The script creates a separate in-memory debug copy with Z, M and R added to its outputs using inferred metadata. It disables graph optimization in the debug session for easier observation. The saved model remains unchanged. Both sessions are tested against independent NumPy calculations with two input cases. Requesting Z from the original session is not valid because it is not a declared graph output.

### Read main.cpp

C++ creates runtime tensors with `Ort::Value::CreateTensor<float>()`, supplies X and B and requests Y. It calculates an independent reference trace for Z, M, R and Y, then checks the actual output shape, type and data. Printed intermediate values in C++ are reference calculations, not fetched ONNX Runtime intermediates. Input buffers remain valid through execution.

## 6. Run the lab

Extract into `robotics/onnx/`, replacing the Node scaffold only (back up any local edits first).

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx/03_node
make help
make setup       # optional if dependencies are already installed
make generate
make inspect
make build
make run
make test
```

Run `make run MODE=python` or `make run MODE=cpp` separately. The default native SDK is `robotics/third_party/onnxruntime`; override it with `make build ONNXRUNTIME_ROOT=/path/to/sdk`. Override the Python executable with `ONNX_PYTHON=/path/to/python` when needed. `make clean` removes this lab's generated artifacts only. Regenerate after cleaning.

Expected case 1 output:

```text
Y [2, 3]
0 6 20
8 0 36
```

Case 2: X = [[2,-3,1],[-5,0,4]], B = [2,-1,0.5]; Y = [[12,0,2.25],[0,0,6.75]].

## 7. EXPERIMENT — Learn by changing the code

Back up the original source. After changing model code, use `make generate`; restore the baseline before each independent experiment. Some changes deliberately cause failures. If generation fails, an older model file may still exist; do not mistake it for the failed model.

| # | Change | Predict and verify |
|---|---|---|
| 1 | Rename AddOffsetNode to OffsetV2 | Same output: node names are not data edges. |
| 2 | Rename Z to Z2 in its producer and both consumers | Valid, same Y; adjust debug script's Z references too. |
| 3 | Rename only the producer's Z to Z2 | Checker rejects missing Z. |
| 4 | Put ScaleNode before AddOffsetNode in make_graph | Checker rejects invalid topological order. |
| 5 | Change ScaleNode's output from M to Z | Checker rejects the invalid graph (duplicate definition or unresolved dependency). |
| 6 | Replace Mul with Add in ScaleNode | Valid structure; original numerical test should fail. |
| 7 | Change input values in both inference programs | No regeneration needed if shape/type stay compatible. |
| 8 | Add Z as a graph output | Z becomes externally fetchable; update debug and public-interface checks accordingly. |
| 9 | Replace Relu with Identity | Negative R elements survive; original numerical test fails. |
| 10 | Open model/node.onnx with Netron | Trace both Add instances, fan-out and merge. |

Experiments 3–5 demonstrate structural errors. Experiments 6 and 9 demonstrate why a structurally valid model can still compute an unexpected result. In experiment 6, case 1 Y becomes [[0,6,13],[9,0,21]]. In experiment 9 it equals R, including -2 and -6. Restore original source and model files before final verification.

## 8. VERIFY — Knowledge check

1. What is the difference between an operator and a node?
2. Which field connects two nodes?
3. Can two nodes use the same operator?
4. Why can Z have two consumers but not two producers?
5. Why must AddOffsetNode precede ScaleNode?
6. Does renaming a node change its calculation?
7. How many public outputs and intermediates exist here?
8. Can the original runtime session fetch Z directly?
9. Does the checker prove numerical correctness?
10. What happens to negative R elements at ActivationNode?

<details>
<summary>Answers</summary>

1. Operator defines computation; node invokes it on named values.
2. Matching producer output value names and consumer input value names.
3. Yes, both AddOffsetNode and MergeNode use Add.
4. Fan-out is allowed; each produced value must have a unique definition.
5. It produces Z, which ScaleNode requires.
6. No, if its computational properties and value names stay the same.
7. One output Y; three intermediates Z, M, R.
8. Not via ordinary session.run unless exposed as a graph output.
9. No; numerical testing is separate.
10. Relu replaces them with zero.

</details>

## 9. Mastery checklist

- [ ] WHAT: explain NodeProto and core fields.
- [ ] WHY: explain how nodes express computation.
- [ ] WHEN: know when to author, inspect or modify nodes.
- [ ] WHERE: locate nodes and values within GraphProto.
- [ ] HOW: create and connect nodes, predict the output.
- [ ] Distinguish operator, node and value names.
- [ ] Explain producer, consumer, fan-out and merge.
- [ ] Explain topological order and unique produced values.
- [ ] Distinguish intermediate values and public outputs.
- [ ] Trace intermediate shapes and runtime debug values.
- [ ] Distinguish structural and numerical validation.
- [ ] Pass Python and C++ tests and finish experiments.

## 10. References and next lesson

- [ONNX IR specification](https://onnx.ai/onnx/repo-docs/IR.html)
- [ONNX helper API](https://onnx.ai/onnx/api/helper.html)
- [ONNX with Python](https://onnx.ai/onnx/intro/python.html)
- [ONNX operators](https://onnx.ai/onnx/operators/)
- [Shape inference](https://onnx.ai/onnx/api/shape_inference.html)
- [ONNX Runtime](https://onnxruntime.ai/docs/)
- [Netron](https://netron.app/)

Next: **Lesson 04 — Attribute**, where we configure node behavior and distinguish static attributes from tensor inputs.

Design choices: CPU, C++17, opset 13 and IR 8 match earlier labs. The model is hand-authored, not trained. Actual ONNX validation/inference and native SDK compilation require local verification; the authoring environment lacks ONNX and ONNX Runtime.
