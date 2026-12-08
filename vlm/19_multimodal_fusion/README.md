# Project 19: Multimodal Fusion

## Concept and mathematics
Concatenate projected visual and text embeddings with equal width; causal attention lets later text positions retrieve earlier image information. Fixed tensors illustrate conditioning.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
0.59888790732 1.20333627804 1 1
```

## Exercise
Replace visual tokens with zeros and compare the final text feature.

After changing the fixture, calculate a new expected result independently before updating the regression test.
