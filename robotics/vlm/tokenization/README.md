# VLM Learning Lab 03 — Tokenization

## Learning objective

A tokenizer maps text into integer IDs. This example uses whitespace-separated words and a toy vocabulary: <unk>=0, red=1, square=2, blue=3. Real subword tokenizers have additional rules and special tokens.

## How it works

Both languages read the same local teaching fixture `model/tokenization.txt`. `src/create_model.py` writes the input values; `src/inspect_model.py` displays them. Read `src/inference.py` and `src/main.cpp` side by side. These are deterministic educational computations with no pretrained weights.

Default input:

```text
red square blue robot
```

Expected flattened output (floating-point tolerance applies):

```text
1 2 3 0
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

Try square red robot red. Why does robot become 0?

Edit the fixture after generation, run both implementations and predict the output. `make test` checks the **original** fixture against `expected.txt`; restore it with `make generate` before testing again (or deliberately update the expected reference).

## Mastery checklist

- [ ] Explain the concept without code.
- [ ] Trace the input values, shape and output by hand.
- [ ] Run Python and C++ and compare their results.
- [ ] Modify the fixture, predict the output, and explain the observed result.

[Workspace instructions](../README.md)
