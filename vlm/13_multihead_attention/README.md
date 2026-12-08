# Project 13: Multihead Attention

## Concept and mathematics
Two width-one heads attend independently with a causal mask, then concatenate their results. Identity Q/K/V projections keep the example small.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
1 2 2.99505475369 3.99932929974 4.99990919602 5.9999877115
```

## Exercise
Disable causal masking and compare the first token.

After changing the fixture, calculate a new expected result independently before updating the regression test.
