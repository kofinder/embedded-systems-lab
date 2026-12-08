# Project 08: Patch Embedding

## Concept and mathematics
Split a 4x4 single-channel image into nonoverlapping 2x2 patches, flatten each, then multiply by W (4x2) to obtain visual tokens.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
4 6 8 10 20 22 24 26
```

## Exercise
Change patch projection weights and trace each output.

After changing the fixture, calculate a new expected result independently before updating the regression test.
