# Project 16: Vision Transformer

## Concept and mathematics
A toy ViT uses a CLS token, projected patches with positional values, a Transformer encoder, and a fixed classification head. Input patches are preflattened.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
-1.40450910103 2.2499666947
```

## Exercise
Swap patches to see the effect of positional information.

After changing the fixture, calculate a new expected result independently before updating the regression test.
