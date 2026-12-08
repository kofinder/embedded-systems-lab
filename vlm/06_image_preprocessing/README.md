# Project 06: Image Preprocessing

## Concept and mathematics
Nearest-neighbor resize maps output (i,j) to floor(i*H/newH), floor(j*W/newW). CHW stores channel planes; normalize uint8 with x/255.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
1 1 0 0 1 1 0 0 0 0 1 1 0 0 1 1 0 0 1 1 0 0 1 1 0 0 1 1 0 0 1 1 0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1
```

## Exercise
Change output size and implement mean/std normalization.

After changing the fixture, calculate a new expected result independently before updating the regression test.
