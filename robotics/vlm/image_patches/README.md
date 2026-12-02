# VLM Learning Lab 04 — Image patches

## Learning objective

ViT divides images into patches before encoding. A 4×4 grayscale image with patch size 2 yields four flattened patches of length four. Patch order is row-major. Real RGB patches have P×P×C values.

## How it works

Both languages read the same local teaching fixture `model/image_patches.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16
```

Expected flattened output (floating-point tolerance applies):

```text
1 2 5 6 3 4 7 8 9 10 13 14 11 12 15 16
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

Draw the 4×4 image and identify which four values belong to each patch.

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
