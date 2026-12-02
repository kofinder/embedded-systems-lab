# VLM Learning Lab 02 — Image preprocessing

## Learning objective

An RGB image has shape HWC. Neural image encoders often expect NCHW and normalized float values. Here H=1, W=2, C=3: red then blue. Divide by 255 and transpose channels; real models use their own normalization.

## How it works

Both languages read the same local teaching fixture `model/image_processing.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
255 0 0  0 0 255
```

Expected flattened output (floating-point tolerance applies):

```text
1 0 0 0 0 1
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

Replace the blue pixel with green [0,255,0]. Predict NCHW memory order.

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
