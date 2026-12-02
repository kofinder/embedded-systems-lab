# VLM Learning Lab 11 — Symmetric INT8 quantization

## Learning objective

Quantization approximates float values using integer codes and a scale. s=max(abs(x))/127; q=clip(round(x/s),-127,127); reconstructed x=q*s. This lab demonstrates weight-like scalar quantization, not a quantized VLM runtime. Both implementations use ties-to-even rounding.

## How it works

Both languages read the same local teaching fixture `model/quantization.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
-2 -1 0 0.6 2
```

Expected flattened output (floating-point tolerance applies):

```text
0.015748031496 -127 -64 0 38 127 -2 -1.0078740157 0 0.59842519685 2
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

Compare reconstructed values to originals; try a large outlier and observe precision loss.

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
