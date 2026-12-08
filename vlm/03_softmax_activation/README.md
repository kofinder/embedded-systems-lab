# Project 03: Softmax Activation

## Concept and mathematics
ReLU=max(0,x), sigmoid=1/(1+exp(-x)), GELU=x*(1+erf(x/sqrt(2)))/2. Stable softmax subtracts the maximum before exponentiation.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
0 0 2 0.26894142137 0.5 0.880797077978 -0.158655253931 0 1.9544997361 0.0420100661341 0.114195199385 0.843794734481
```

## Exercise
Add 1000 to each softmax input; probabilities should stay unchanged.

After changing the fixture, calculate a new expected result independently before updating the regression test.
