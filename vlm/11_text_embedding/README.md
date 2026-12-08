# Project 11: Text Embedding

## Concept and mathematics
Embedding lookup selects a row of E using token ID. Add sinusoidal position features sin(p), cos(p) for width 2.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
3 5 1.84147098481 2.54030230587 3.90929742683 3.58385316345
```

## Exercise
Compare repeated token IDs at different positions.

After changing the fixture, calculate a new expected result independently before updating the regression test.
