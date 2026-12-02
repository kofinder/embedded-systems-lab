# VLM Learning Lab 05 — Embeddings and positional information

## Learning objective

An embedding table maps a token ID to a vector. Add position vectors to tell the model where each token occurs. Fixture: 3×2 embedding table, two token IDs, and 2×2 positional vectors.

## How it works

Both languages read the same local teaching fixture `model/embeddings.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
1 0  0 1  1 1  2 0  0.1 0.2 0.3 0.4
```

Expected flattened output (floating-point tolerance applies):

```text
1.1 1.2 1.3 0.4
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

Swap the token IDs; explain why the position vectors stay in place.

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
