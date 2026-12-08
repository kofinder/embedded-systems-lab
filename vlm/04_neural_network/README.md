# Project 04: Neural Network

## Concept and mathematics
A single linear neuron predicts y=w*x+b. For squared loss (y-t)^2/2, gradients are (y-t)*x and (y-t). Gradient descent subtracts learning_rate times gradient.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
1.99999809265 0.999999046326 4.99999523163
```

## Exercise
Train on several input/target pairs instead of one.

After changing the fixture, calculate a new expected result independently before updating the regression test.
