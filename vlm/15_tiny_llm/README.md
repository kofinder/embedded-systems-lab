# Project 15: Tiny Llm

## Concept and mathematics
A toy autoregressive decoder uses causal Transformer features, a fixed vocabulary head, argmax, and appends the predicted token. Fixed weights demonstrate generation, not learned language.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
0 1 2 0
```

## Exercise
Add EOS stopping and train a vocabulary head on a tiny corpus.

After changing the fixture, calculate a new expected result independently before updating the regression test.
