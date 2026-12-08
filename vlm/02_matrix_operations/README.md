# Project 02: Matrix Operations

## Concept and mathematics
Matrix multiplication C[i,j]=sum_k A[i,k]B[k,j]. Cosine similarity is dot(a,b)/(norm(a)*norm(b)).

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
4 4 10 8 0.9838699101
```

## Exercise
Try orthogonal vectors and verify cosine similarity is zero.

After changing the fixture, calculate a new expected result independently before updating the regression test.
