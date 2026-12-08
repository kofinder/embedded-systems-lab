<!-- Phase 08 | Folder: 08_model | Model: model.onnx -->

# Lesson 08 — ONNX Model (ModelProto)

> Embedded Systems and Robotics Lab | Python + C++17 | CPU | IR 8 | Opset 13

## 1. WHAT — What is a model?

An ONNX model is a serialized `ModelProto` describing a computation and the information necessary to interpret it. A graph is the computation; a model is the envelope that contains the graph and model-level information. This lesson uses a tiny manually parameterized neural network, not a trained classifier.

```text
ModelProto
├── ir_version
├── opset_import[] (domain, version)
├── model_version
├── producer_name / producer_version
├── domain / doc_string
├── metadata_props[] (key, value)
└── graph (GraphProto)
    ├── input[]       (ValueInfoProto)
    ├── initializer[] (TensorProto)
    ├── node[]        (NodeProto → AttributeProto)
    ├── value_info[]  (ValueInfoProto)
    └── output[]      (ValueInfoProto)
```

Models may also include local functions, training information and other fields. The example needs none of these. Large models can store tensor payloads in separate external-data files; this lab uses one self-contained file.

## 2. WHY — Why package a graph as a model?

A consumer needs to know not just the operations but which representation and operator definitions to use. Metadata provides provenance and documents assumptions such as feature order, units, training data revision or model purpose. Metadata alone does not enforce those assumptions or perform preprocessing. Your application must enforce its own semantic contract.

## 3. WHEN — When do we use ModelProto?

| Stage | Responsibility |
|---|---|
| Authoring | Construct graph, set versions and metadata |
| Export | Translate a trained model into a compatible representation |
| Validation | Check graph and model structure |
| Release | Assign a model revision and record provenance |
| Distribution | Save the file and any external data together |
| Deployment | Load a supported model into the runtime |
| Maintenance | Compare revisions and verify numerical behavior |

## 4. WHERE — Where does the model exist?

- Python authoring process: a protobuf `onnx.ModelProto` object.
- Disk: serialized protobuf bytes in `model/model.onnx`.
- Runtime: an inference session loads the model, resolves operators, performs permitted optimizations and executes kernels. A session is not the same thing as the original protobuf.
- Python and C++ applications: runtime tensors are supplied to the session, not written into the model file.

## 5. HOW — Model versions

| Field | Lab value | Meaning |
|---|---|---|
| `ir_version` | 8 | Representation specification |
| `opset_import` | `('', 13)` | Standard operator definitions (empty domain = ai.onnx) |
| `model_version` | 1 | Model author's revision integer |
| `producer_name` | EmbeddedSystemsLab | Authoring tool name |
| `producer_version` | 1.0.0 | Authoring tool version |
| `domain` | lab.embedded | Model namespace, not node operator domain |
| `doc_string` | Lesson description | Documentation |
| `metadata_props` | 3 string pairs | Custom metadata |

ONNX and ONNX Runtime package versions are separate again. Check the runtime compatibility documentation and execution provider kernel support before deployment. An opset import selects a version of the operator set; each node uses the applicable schema for its operator and domain. A node does not have an independent opset version field. The model domain does not change the default domain of its nodes.

Do not simply edit `ir_version` or `opset_import` to force an unsupported model to load. Re-export with supported versions or use an applicable version conversion tool, and verify numerical equivalence. Conversion is not available for every model or version pair. A model that passes `onnx.checker` can still fail to load or execute in a particular runtime.

## 6. The model architecture

```text
X [N,3] ── MatMul(W [3,2]) ── Z [N,2]
                            │
                         Add(B [2])
                            │
                          A [N,2]
                            │
                           Relu
                            │
                          Y [N,2]
```

The weights are `[[1,-1],[2,0],[-1,2]]`, bias `[0.5,-0.5]`. For a row `[a,b,c]`:

```text
Y0 = max(0, a + 2*b - c + 0.5)
Y1 = max(0, -a + 2*c - 0.5)
```

There are 3 nodes, 2 initializers, 2 intermediate specifications, 1 public input, 1 public output and 8 FLOAT32 parameters (32 raw bytes). The serialized file is larger than 32 bytes because it stores structure, names, types and metadata.

For X = `[1,2,3]`, Z = `[2,5]`, A = `[2.5,4.5]`, Y = `[2.5,4.5]`. For X = `[-2,0,2]`, A = `[-3.5,5.5]` and Y = `[0,5.5]`.

## 7. Source code walkthrough

### Model creation (`src/create_model.py`)

1. Declare the public IO as `ValueInfoProto`.
2. Store W and B as `TensorProto` initializers.
3. Build three nodes and a `GraphProto`.
4. Construct the envelope using `helper.make_model`:

```python
model = h.make_model(
    graph, ir_version=8,
    opset_imports=[h.make_opsetid('', 13)],
    producer_name='EmbeddedSystemsLab', producer_version='1.0.0',
    domain='lab.embedded', model_version=1,
    doc_string='Educational model',
)
```

5. Add custom string metadata using `h.set_model_props(model, props)` (this replaces the metadata list; preserve existing entries when editing).
6. Infer intermediate shapes and validate the result.
7. Save the model, reload it, validate it again and compare the protobuf objects.

### Model inspection (`src/inspect_model.py`)

Read model-level fields, graph-level fields, initializer values, installed library versions and file size. Compare SHA-256 of the file and of the serialized graph. Hashes identify exact bytes, not mathematical equivalence or authenticity. Protobuf serialization is not a universal canonical representation across tools or versions.

### Python inference (`src/inference.py`)

- Load the baseline from its file path.
- Load the same baseline from serialized bytes.
- Copy the model, change revision and documentation metadata only, and create a fresh session from the copy's bytes.
- Verify all three sessions against independent reference equations for batch sizes 1, 2 and 4.
- Verify the saved file is unchanged and malformed protobuf bytes are rejected.

```python
metadata = session.get_modelmeta()
print(metadata.version)  # Model revision, not IR or opset
print(metadata.custom_metadata_map)
```

### C++ inference (`src/main.cpp`)

Load the same model using `Ort::Session`, inspect metadata using `GetModelMetadata()`, then create CPU tensors using `Ort::Value::CreateTensor<float>()`. The caller-owned input buffer remains alive through `Run()`. Verify output shape, data type and every element against independent C++ reference equations. Runtime metadata is a subset of the full ModelProto; use the Python ONNX library for full protobuf inspection.

## 8. Build and run in the shared workspace

Place the extracted `model/` lab under `robotics/onnx/`, alongside `common/`, `tensor/`, `graph/`, etc. The inner `model/` is the generated-artifact directory, not another lab.

```text
robotics/onnx/08_model/
├── Makefile
├── CMakeLists.txt
├── README.md
├── model/                 # model.onnx generated here
└── src/
    ├── create_model.py
    ├── inspect_model.py
    ├── inference.py
    └── main.cpp
```

From the lab root:

```bash
make setup
make generate
make inspect
make build
make run
make test
```

Use `make run MODE=python`, `make run MODE=cpp`, `make clean`, or `make help` as in previous labs. The shared infrastructure uses `robotics/.venvs/onnx` and `robotics/third_party/onnxruntime`. If necessary, override with `make build ONNXRUNTIME_ROOT=/path/to/sdk`. C++ requires the native SDK, not just the Python package. `make clean` removes generated models/build artifacts according to the shared script.

Expected numerical outputs (same for every session):

```text
Y [1,2]: 2.5 4.5
Y [2,2]: 2.5 4.5 0 5.5
Y [4,2]: 2.5 4.5 0 5.5 0.5 0 0 0
```

## 9. EXPERIMENT — Practice deliberately

Restore the baseline source/model after each exercise. Use temporary copies for experiments. Never deploy an experimentally modified model as a production artifact.

| # | Experiment | Expected learning |
|---|---|---|
| 1 | Run generate and inspect | Identify the model envelope |
| 2 | Change `producer_name` | Metadata changes, computation stays the same |
| 3 | Change `model_version` | Revision is independent of IR and opset |
| 4 | Add a metadata key documenting units | Runtime exposes it; does not enforce units |
| 5 | Change `doc_string` | File hash changes; graph hash stays the same |
| 6 | Change only graph documentation | Graph hash changes without changing math |
| 7 | Change a weight | Graph and numerical results may change; baseline reference catches mismatch |
| 8 | Change runtime batch size | Same model supports dynamic N |
| 9 | Compare file and bytes sessions | Identical outputs for this self-contained model |
| 10 | Run metadata-only revision experiment | New session sees new revision; saved model unchanged |
| 11 | Inspect `onnx.IR_VERSION` vs model IR | Authoring library version is not file version |
| 12 | Try duplicate metadata keys in a temporary protobuf | ONNX checker should reject duplicate keys |
| 13 | Load malformed bytes | Parse error; not every byte sequence is a model |
| 14 | Open model in Netron | Observe graph, model properties and parameter tensors |

For 12, use a copy and `m.metadata_props.add(key=m.metadata_props[0].key, value='duplicate')`, then run `onnx.checker.check_model(m)`; catch `onnx.checker.ValidationError`. Do not save the invalid copy over your baseline. For 7, restore W after observing the baseline mismatch. For opset experiments, compare official schemas instead of arbitrarily changing version numbers. For example Softmax-11 and Softmax-13 have different semantics for certain higher-rank tensors; version changes can alter behavior.

## 10. VERIFY — Knowledge check

Try answering without reading the answers.

1. What is the difference between ModelProto and GraphProto?
2. What does IR version describe?
3. What does opset version describe?
4. Does changing model_version automatically change mathematical results?
5. Is model domain the same as a node's operator domain?
6. Why does the file size exceed the raw parameter size?
7. What is the difference between onnx.load and InferenceSession?
8. Does a file hash establish mathematical equivalence?
9. Can a valid ONNX model fail on a specific runtime?
10. Why create a new session after editing a model?

### Answers

1. ModelProto contains the graph and model-level information; GraphProto describes connected computations and their values.
2. The version of the representation specification.
3. The version of an imported operator set, for a particular domain.
4. No; the revision number is metadata, unless external application logic uses it to change behavior.
5. No; model namespace and operator namespace are distinct.
6. Serialization also includes graph definitions, types, metadata and other fields.
7. `onnx.load` deserializes an authoring object; `InferenceSession` prepares an executable model.
8. No; equivalent computations may have different bytes and hashes.
9. Yes; runtime IR/opset/provider/operator support and resource constraints may differ.
10. A loaded session does not automatically update when the source protobuf or file changes.

## 11. Mastery checklist

- [ ] Explain all five W/H questions.
- [ ] Locate GraphProto, NodeProto, TensorProto, AttributeProto and ValueInfoProto within ModelProto.
- [ ] Explain IR, opset, model and producer versions independently.
- [ ] Understand model vs operator domain.
- [ ] Read and edit custom metadata without changing graph mathematics.
- [ ] Save, load and validate a model.
- [ ] Distinguish protobuf serialization from runtime execution.
- [ ] Explain what file and graph hashes do and do not prove.
- [ ] Verify equivalent file, bytes and metadata-only inference.
- [ ] Run Python and C++ and explain their metadata interfaces.
- [ ] Explain compatibility limits and why version edits are not a conversion.

## 12. References and next lesson

- [ONNX IR specification](https://onnx.ai/onnx/repo-docs/IR.html)
- [ONNX versioning](https://onnx.ai/onnx/repo-docs/Versioning.html)
- [ONNX Python tutorial](https://onnx.ai/onnx/intro/python.html)
- [ONNX Runtime compatibility](https://onnxruntime.ai/docs/reference/compatibility.html)
- [ONNX Runtime C++ ModelMetadata](https://onnxruntime.ai/docs/api/c/struct_ort_1_1_model_metadata.html)

Next: Lesson 09 — Runtime (session options, execution providers, graph optimization, latency, throughput and profiling).

Authoring decisions: IR 8, opset 13, CPU and C++17 match previous labs. Weights are hand-selected. The lab is not a trained production AI model. Python syntax and independent numerical reference paths can be tested without ONNX; actual model creation, checker and runtime-dependent C++ execution require the local ONNX installation.
