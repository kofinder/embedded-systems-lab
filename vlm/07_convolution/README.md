# Project 07: Convolution

## Concept and mathematics
A 2D valid convolution-like cross-correlation sums products of a kernel and local pixels. Max pooling takes the largest activation.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
-4 -4 -4 -4 -4
```

## Exercise
Implement zero padding and stride 2.

After changing the fixture, calculate a new expected result independently before updating the regression test.
