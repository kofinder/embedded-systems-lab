# Project 05: Image Pixels

## Concept and mathematics
RGB stores three channels per pixel. Grayscale luminance approximation is 0.299R+0.587G+0.114B.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
76.245 149.685 29.07 255
```

## Exercise
Compute grayscale for a black pixel and a yellow pixel.

After changing the fixture, calculate a new expected result independently before updating the regression test.
