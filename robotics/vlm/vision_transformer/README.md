# VLM Learning Lab 07 — Vision transformer block

## Learning objective

A minimal pre-norm encoder block applies layer normalization, attention, a residual connection, a tiny ReLU feed-forward layer and a second residual. Here X is already patch embeddings, Q/K/V and both FFN weight matrices are identity, no bias or learned affine normalization. Real ViTs use learned projections, multiple heads and larger MLPs.

## How it works

Both languages read the same local teaching fixture `model/vision_transformer.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
1 -1 -1 1
```

Expected flattened output (floating-point tolerance applies):

```text
2.88837673681 -1.88837813895 -1.88837813895 2.88837673681
```

## Practical laboratory

From this lab directory after preparing the shared environment:

```bash
make setup
make generate
make inspect
make build
make run
make test
```

`make run MODE=python` or `make run MODE=cpp` runs just one language.

## Experiment

Set both tokens equal. Observe how normalization and attention change the residual.

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
