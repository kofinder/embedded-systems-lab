<!-- Phase 07 | Folder: 07_graph | Model: graph.onnx -->

# Lesson 07 — ONNX Graph

A practical laboratory for understanding `GraphProto`, dataflow, dependency ordering, branching and merging, shape inference and validation. Uses the shared ONNX learning workspace (`../common/`), Python and C++17, opset 13, IR version 8 and CPU inference. No new environment or SDK is required if the earlier labs already work.

## 1. WHAT — What is a graph?

An ONNX dataflow graph describes a computation. Nodes invoke operators (or model-local functions); named values connect their input and output ports. A graph is not a picture, a tensor, a trained parameter or an execution schedule. The picture in Netron is a visualization of the serialized data structure. `GraphProto` is contained in `ModelProto.graph`.

| GraphProto field | Representation | Meaning |
|---|---|---|
| `name` | string | Graph identifier |
| `input` | ValueInfoProto list | Public input specifications |
| `initializer` | TensorProto list | Stored parameter data |
| `node` | NodeProto list | Computational operations in topological order |
| `value_info` | ValueInfoProto list | Optional intermediate specifications |
| `output` | ValueInfoProto list | Public output specifications |
| `doc_string` | string | Documentation |

A value is identified by its name, not by a node name. The same value may be consumed by several nodes. The graph must be acyclic and node-produced values have unique definitions (single static assignment, SSA). An initializer may share a graph input name to specify a default value. In this lab none do.

## 2. WHY — Why use a graph?

A graph expresses an entire function rather than isolated operators. It records dependencies, permits independent branches, supports reusable parameter values and lets a runtime plan and optimize execution. Runtime implementations may fuse nodes, reuse memory or schedule independent work differently while preserving the model's semantics. Topological order is a valid dependency order, not a promise about runtime scheduling, thread parallelism or latency.

## 3. WHEN — When to use a graph?

- Manually constructing simple models or testing operators.
- Exporting trained networks from PyTorch or another framework.
- Inspecting model input/output contracts and intermediate shapes.
- Debugging invalid dependencies or numerical errors.
- Preparing graphs for inference, optimization and deployment.

## 4. WHERE — Where graphs appear

```text
ModelProto
  graph: GraphProto
    input: ValueInfoProto
    initializer: TensorProto
    node: NodeProto
      input/output: names of graph values
      attribute: AttributeProto
    value_info: ValueInfoProto
    output: ValueInfoProto
```

A graph may also occur as a graph-valued attribute in control-flow operators. This lab covers one top-level feed-forward graph, not subgraph scoping or Loop/If semantics.

## 5. HOW — Build a residual network

```mermaid
flowchart TD
  X["X: N × 3"] --> M1[MatMul]
  W1["W1: 3 × 4"] --> M1
  M1 -->|A| A1[Add]
  B1["B1: 4"] --> A1
  A1 -->|Z| R[Relu]
  R -->|H| M2[MatMul]
  W2["W2: 4 × 3"] --> M2
  M2 -->|Q| A2[Add]
  B2["B2: 3"] --> A2
  A2 -->|F| M[Add residual]
  X --> M
  M -->|L| S[Softmax axis 1]
  M --> LO[Public output L]
  S --> YO[Public output Y]
```

A residual (skip) connection passes the original X to a later merge. Unlike a cycle, both edges travel forward in dependency order. The network's main branch transforms X from 3 features to 4, then back to 3 so it can add the original X. L is both a graph output and a node input. Y contains normalized scores, not calibrated probabilities of actual robot events: these weights are handwritten and not trained.

| Order | Node name | Operator | Inputs | Output | Shape |
|---:|---|---|---|---|---|
| 1 | HiddenLinear | MatMul | X, W1 | A | [N,4] |
| 2 | HiddenBias | Add | A, B1 | Z | [N,4] |
| 3 | HiddenActivation | Relu | Z | H | [N,4] |
| 4 | OutputLinear | MatMul | H, W2 | Q | [N,3] |
| 5 | OutputBias | Add | Q, B2 | F | [N,3] |
| 6 | ResidualMerge | Add | F, X | L | [N,3] |
| 7 | ClassScores | Softmax | L | Y | [N,3] |

All values use FLOAT32. X has shape `[N,3]`; N is a symbolic batch dimension. There are two public outputs L and Y, and five intermediate values A, Z, H, Q, F. The explicit attribute is Softmax `axis=1`.

### Initializers

```text
W1 = [[1,0,-1,1], [0,1,1,0], [1,-1,0,1]]  # 12 elements
B1 = [0,1,0,-1]                           # 4
W2 = [[1,0,0], [0,1,0], [0,0,1], [-1,1,0]] # 12
B2 = [0.5,-0.5,1]                          # 3
```

Total: 31 elements × 4 bytes = 124 raw parameter bytes. Model size and runtime memory include other data and allocations.

### Hand calculation

For X = [[1,2,3]]:

```text
A = X @ W1 = [4,-1,1,4]
Z = A + B1 = [4,0,1,3]
H = max(0,Z) = [4,0,1,3]
Q = H @ W2 = [1,3,1]
F = Q + B2 = [1.5,2.5,2]
L = F + X = [2.5,4.5,5]
Y = softmax(L) ≈ [0.048611,0.359188,0.592201]
```

Softmax uses exp(L - max(L)) / sum(exp(L - max(L))) across each row. Subtracting the maximum improves numerical stability and preserves the mathematical result. Each row sums to approximately one, subject to floating-point rounding.

### Build GraphProto

See `src/create_model.py` for the complete code. The central function is:

```python
graph = h.make_graph(nodes, 'ResidualGraph', [X], [L, Y],
                     initializer=weights)
model = h.make_model(graph, producer_name='ONNXGraphLab',
                     ir_version=8, opset_imports=[h.make_opsetid('', 13)])
onnx.checker.check_model(model, full_check=True)
model = onnx.shape_inference.infer_shapes(model, check_type=True, strict_mode=True)
onnx.checker.check_model(model, full_check=True)
```

Shape inference fills intermediate type and shape information; it does not calculate the actual output tensor values. The checker validates the model structure and, with full_check, performs shape-inference checking. Validity does not establish numerical accuracy or runtime support. Runtime inference and independent reference tests serve different purposes.

## 6. Project architecture and commands

Extract the archive into `robotics/onnx/` (where `common/` already exists). Back up changed files before overwriting.

```text
07_graph/
├── Makefile
├── CMakeLists.txt
├── README.md
├── model/
│   └── .gitkeep
└── src/
    ├── create_model.py
    ├── inspect_model.py
    ├── inference.py
    └── main.cpp
```

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx/07_graph
make help
make setup       # optional when shared Python packages are installed
make generate    # creates model/graph.onnx
make inspect
make run MODE=python
make build
make run MODE=cpp
make run         # both implementations
make test        # CTest for C++ inference
make clean       # removes generated lab files; regenerate before running
```

The scripts reuse `robotics/.venvs/onnx` and the ONNX Runtime SDK in `robotics/third_party/onnxruntime`. Override `ONNXRUNTIME_ROOT` for a different SDK path if needed. The archive contains only the new lab, not shared infrastructure or external libraries.

### File responsibilities

- `create_model.py`: define parameters, inputs, nodes, outputs and graph; validate, infer shapes, save model.
- `inspect_model.py`: print graph fields, initializers, producer/consumer edges and dependency depth.
- `inference.py`: execute public outputs for N=1,2,4; expose intermediates in a temporary copy; test invalid graph copies; verify against independent NumPy calculations.
- `main.cpp`: create CPU input tensor and run the same model for N=1,2,4; compare both public outputs against independent C++ calculations.
- `Makefile`, `CMakeLists.txt`: delegate to `../common/`.

## 7. Inspect dependencies and shapes

Expected graph summary:

```text
Graph: ResidualGraph; IR: 8
Nodes: 7 Inputs: 1 Outputs: 2 Initializers: 4 Intermediate specs: 5
Raw initializer bytes: 124
Longest public-output dependency depth: 7
```

Depth is computed as 1 plus the maximum depth of a node's inputs (graph inputs and initializers have depth zero). X has two consumers: HiddenLinear and ResidualMerge. L has two destinations: ClassScores and the public graph output. A public output is not a computation node.

Use [Netron](https://netron.app/) to inspect the generated model. The ONNX file retains the original graph even if a runtime internally optimizes it.

## 8. Verify execution

The expected baseline logits and normalized scores for N=2 are:

```text
L [2,3]: 2.5 4.5 5 -1.5 -0.5 5
Y [2,3]: 0.04861083 0.35918811 0.59220105 0.00149508 0.00406405 0.99444085
```

The debug session exposes A, Z, H, Q and F as additional outputs in a temporary model copy, with graph optimizations disabled. The saved original is not changed. Debugging output can affect execution plans, so do not use this session for production benchmarking.

To test just the reference computations without ONNX packages or a native SDK (NumPy is still required for Python):

```bash
../../.venvs/onnx/bin/python src/inference.py --reference-only
g++ -std=c++17 -DREFERENCE_ONLY src/main.cpp -o /tmp/onnx_graph_reference
/tmp/onnx_graph_reference
```

These are mathematical reference calculations, not ONNX Runtime tests.

## 9. Practical experiments

Restore baseline files after each exercise. If you intentionally change the computation, update the independent Python and C++ references and any affected shapes before expecting verification to pass. Generated models are not source files.

| # | Exercise | Expected observation |
|---|---|---|
| 1 | Run `make inspect` and find graph inputs, outputs, nodes and initializers | Distinct GraphProto fields |
| 2 | Trace X and L consumers | Fan-out and a public output reused internally |
| 3 | Calculate all intermediates for X=[1,2,3] manually | Match debug outputs |
| 4 | Change input batch size to 3 in both inference programs | No regeneration needed; output shape [3,3] |
| 5 | Remove `infer_shapes` and generate; inspect only | Intermediate specs absent; restore before debug inference |
| 6 | Move HiddenBias before HiddenLinear | Checker rejects invalid ordering |
| 7 | Rename H only at its consumer | Checker rejects undefined value |
| 8 | Make HiddenBias also produce A | Checker rejects duplicate output definition |
| 9 | Feed L into HiddenLinear instead of X | Checker rejects cyclic dependency / unavailable producer |
| 10 | Replace ResidualMerge with Identity using F as sole input | Skip removed, L=F; update references |
| 11 | Change Relu to Identity | Negative hidden values survive; update references |
| 12 | Change Softmax axis=0 and regenerate | Columns normalized instead of rows; update references and sum checks |
| 13 | Inspect debug model outputs vs original | Intermediates exposed only in copy |
| 14 | Open graph.onnx in Netron | Visualize branching, merging and parameter shapes |
| 15 | Add an independent Identity branch from X with a new graph output | Multiple valid topological orderings; update IO checks and references |

Experiments 6–9 run automatically in Python on copies and must be rejected. Other changes are manual exercises, not all automated tests.

## 10. Knowledge check

1. What is the difference between ModelProto and GraphProto?
2. What connects nodes: node names or value names?
3. Can a value have multiple consumers?
4. Why can the skip connection be added to F?
5. What is topological ordering?
6. Can two nodes define the same output value?
7. Does shape inference compute actual numerical values?
8. Can an output also be consumed by a node?
9. Does a checker pass guarantee correct predictions?
10. How many initializers and raw parameter bytes does this graph contain?

### Answers

1. ModelProto includes the graph plus model-level information, such as opset imports and IR version; GraphProto describes computation and its value interface.
2. Value names. 3. Yes. 4. Both have shape [N,3] and compatible dtype. 5. Every producer precedes its consumer. 6. No. 7. Not ordinary runtime results; shape inference primarily annotates types and shapes, with limited data propagation supported by ONNX. 8. Yes, L is an example. 9. No; numerical verification is separate. 10. Four, containing 31 FLOAT32 elements or 124 raw bytes.

## 11. Mastery checklist

- [ ] Explain WHAT, WHY, WHEN, WHERE and HOW of GraphProto.
- [ ] Identify inputs, initializers, nodes, intermediate values and outputs.
- [ ] Trace a value's producer and consumers.
- [ ] Distinguish branching, merging and a cycle.
- [ ] Explain SSA and topological ordering.
- [ ] Explain shape inference vs runtime inference.
- [ ] Calculate this network's result manually.
- [ ] Complete Python and C++ runtime verification.
- [ ] Understand what model validation cannot guarantee.
- [ ] Complete the experiments and explain the results.

## 12. Robotics and next lesson

A graph can represent a sensor preprocessing pipeline, a learned perception network, a feature fusion model or a robot action policy. This lab illustrates graph mechanics only. It is not a trained VLM/VLA policy or a safety-rated robot controller. Next: **Model** — ModelProto, IR version, opset imports, metadata, serialization and compatibility.

## References

- [ONNX IR specification](https://onnx.ai/onnx/repo-docs/IR.html)
- [Shape inference API](https://onnx.ai/onnx/api/shape_inference.html)
- [Checker API](https://onnx.ai/onnx/api/checker.html)
- [ONNX operators](https://onnx.ai/onnx/operators/)
- [ONNX Runtime](https://onnxruntime.ai/docs/)

## Verification at packaging

Python syntax and independent NumPy calculations, standalone C++17 reference compilation and matching outputs, and shared Makefile dry runs are checked. Full ONNX model generation, checker experiments, runtime inference and native SDK build require local verification if ONNX and the SDK are not present in the packaging environment.
