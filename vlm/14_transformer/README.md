# Project 14: Transformer

## Concept and mathematics
A minimal post-norm Transformer block applies attention, residual addition, LayerNorm, a feed-forward ReLU transform, and a second residual/LayerNorm. Fixed weights, no training.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
-0.0460788999328 1.24713002847 -1.20105112854 1.32949384173 -1.0822698465 -0.247223995227
```

## Exercise
Change feed-forward weights and compare normalized outputs.

After changing the fixture, calculate a new expected result independently before updating the regression test.
