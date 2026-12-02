# VLM Learning Lab 08 — Multimodal projector

## Learning objective

Vision and text hidden widths may differ. A learned projector can map visual features into language width: Y=XW+b. Fixture: two 2D visual tokens, a 2×3 weight matrix, a 3D bias, and one text token of width 3. Concatenate projected vision tokens and text token. Real models use model-specific placement and masks.

## How it works

Both languages read the same local teaching fixture `model/multimodal_projector.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
1 2 3 4  1 0 1 0 1 1  0.5 0 0  9 8 7
```

Expected flattened output (floating-point tolerance applies):

```text
1.5 2 3 3.5 4 7 9 8 7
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

Change the bias. Why must projected vision width equal the language embedding width?

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
