# VLM Learning Lab 09 — Autoregressive generation

## Learning objective

A language model predicts logits over vocabulary, chooses the next token, then repeats. This toy decoder uses a transition logits table rather than a neural transformer. Vocabulary: BOS=0, red=1, square=2, EOS=3. Start at BOS, greedy argmax, stop at EOS or six generated IDs. Real models use attention and KV caching.

## How it works

Both languages read the same local teaching fixture `model/language_model.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
0 4 1 0  0 0 5 1  0 0 0 5  0 0 0 5
```

Expected flattened output (floating-point tolerance applies):

```text
1 2 3
```

## Practical laboratory

From this lab directory after preparing the shared environment:

```bash
make setup
make generate
make inspect
make build
make run
make test
```

`make run MODE=python` or `make run MODE=cpp` runs just one language.

## Experiment

Change the first row so token 3 has the highest logit. Observe early stop.

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
