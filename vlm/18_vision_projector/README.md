# Project 18: Vision Projector

## Concept and mathematics
A linear projector maps visual width 2 to language width 3 using Z=VW+b.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
1.1 2.2 -0.7 3.1 4.2 -0.7
```

## Exercise
Change the language width to 4.

After changing the fixture, calculate a new expected result independently before updating the regression test.
