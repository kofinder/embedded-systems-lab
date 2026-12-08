# Project 01: Tensor Engine

## Concept and mathematics
A tensor stores values in a flat buffer with a shape. For row-major shape (2,3), offset(i,j)=3*i+j. Transpose changes index order; reshape preserves flat order.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
5 1 4 2 5 3 6
```

## Exercise
Change the shape to 3 by 2 and compute its transpose.

After changing the fixture, calculate a new expected result independently before updating the regression test.
