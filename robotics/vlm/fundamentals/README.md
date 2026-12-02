# VLM Learning Lab 01 — Vision-language fundamentals

## Learning objective

A VLM connects visual information with text. This tiny similarity model uses two-dimensional hand-designed embeddings, not a trained generative VLM. Compare an image embedding with two text embeddings using cosine similarity.

## How it works

Both languages read the same local teaching fixture `model/fundamentals.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
1 0  1 0  0 1
```

Expected flattened output (floating-point tolerance applies):

```text
1 0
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

Change image embedding from [1,0] to [0,1]. Which text wins?

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
