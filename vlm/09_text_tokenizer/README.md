# Project 09: Text Tokenizer

## Concept and mathematics
Whitespace tokenization splits text into words. Vocabulary maps tokens to integer IDs; unknown words map to UNK. This toy example is ASCII, not a Unicode segmentation implementation.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
1 3 4 0 5 2
```

## Exercise
Build vocabulary dynamically and implement decoding.

After changing the fixture, calculate a new expected result independently before updating the regression test.
