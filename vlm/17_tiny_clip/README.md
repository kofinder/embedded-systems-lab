# Project 17: Tiny Clip

## Concept and mathematics
CLIP-style alignment compares normalized image/text features. Symmetric contrastive cross-entropy uses matching diagonal pairs as targets. Fixed embeddings demonstrate the loss, not encoder training.

## Practical experiment
Read `src/inference.py` and `src/main.cpp` side by side. Trace the fixed input and each intermediate calculation by hand, then run both implementations. Output is a flattened numeric vector in the order emitted by the source.

```bash
make run
make test
```

Expected output:
```text
1.788854382 0.894427191 0.894427191 1.788854382 0.342767891474
```

## Exercise
Swap paired captions and measure how the contrastive loss changes.

After changing the fixture, calculate a new expected result independently before updating the regression test.
