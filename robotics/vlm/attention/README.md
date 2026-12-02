# VLM Learning Lab 06 — Scaled dot-product attention

## Learning objective

Attention computes softmax(QKᵀ/√d) V. Here Q=K=V=X, two tokens of width two, no mask. Subtract the row maximum before exp for numerical stability. This is one attention head, not a full transformer.

## How it works

Both languages read the same local teaching fixture `model/attention.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
1 0 0 1
```

Expected flattened output (floating-point tolerance applies):

```text
0.66976155 0.33023845 0.33023845 0.66976155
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

Make both token vectors identical. Predict attention weights and output.

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
