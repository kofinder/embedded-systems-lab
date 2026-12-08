# Project 10: Bpe Tokenizer

## Concept and mathematics
One BPE training iteration counts adjacent symbol pairs, chooses the most frequent pair (lexicographic tie break), and merges its nonoverlapping occurrences. This fixture uses one ASCII word, not a full tokenizer.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
1 2 2 1
```

## Exercise
Repeat merges until the desired vocabulary size; retain merge rules for decoding.

After changing the fixture, calculate a new expected result independently before updating the regression test.
