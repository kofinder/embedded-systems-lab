# Project 12: Scaled Dot Attention

## Concept and mathematics
QK^T/sqrt(d) gives attention scores. Row softmax gives weights; multiplying by V retrieves a weighted mixture.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
2.66047690135 3.66047690135 3 4
```

## Exercise
Change one key and observe the output.

After changing the fixture, calculate a new expected result independently before updating the regression test.
