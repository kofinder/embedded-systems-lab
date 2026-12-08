# VLM Learning Lab 10 — Train a Tiny VLM from scratch

## Objective

Create a real trainable neural network, learn its parameters using PyTorch, serialize them, and execute the same mathematical graph directly in C++17. No pretrained model, llama.cpp or ONNX is required. This is a toy generative visual question answering (VQA) model, not a general-purpose VLM or a full vision transformer.

## Architecture

```text
RGB image [B,8,8,3]
  -> four 4x4 RGB patches [B,4,48]
  -> learned linear vision encoder + tanh [B,4,16]
  -> learned projector [B,4,32]
  -> visual tokens [B,4,32] ----------------------------+
  -> flatten + global visual projection [B,32] --+      |
                                                 |      v
Question ID [B] -> embedding [B,32] ------------>+-- conditioned BOS/answer tokens
                                                        |
                     [visual tokens, question, BOS, optional answer]
                                                        |
                         position embeddings + causal self-attention
                                                        |
                            residual + tanh feed-forward residual
                                                        |
                                   linear vocabulary head [B,T,12]
                                                        |
                              greedy answer token, then EOS token
```

`TinyVLM` defines 11,740 trainable scalar parameters. The 32-dimensional question embedding and the global visual projection (flattened projected patches, preserving their order) are added to the decoder prefix embeddings. The sequence also contains the four individual visual tokens and a question token. This explicit conditioning is an educational design decision, not the exact architecture of SmolVLM.

The vocabulary is fixed: `<bos>`, `<eos>`, `color`, `shape`, `position`, `red`, `green`, `blue`, `square`, `cross`, `left`, `right`. Each answer has exactly one word plus EOS. The decoder is run twice in inference, without a KV cache. During training it uses teacher forcing (`BOS, true_answer`) and predicts (`true_answer, EOS`). The causal mask prevents the BOS position from seeing the true answer token. The C++ code calculates only the last query for each step, which is equivalent for this one attention block.

A linear operation uses `y = W x + b`; attention is `softmax(Q K^T / sqrt(32)) V` with a causal mask. Training minimizes cross-entropy with AdamW and updates all layers by backpropagation. Inference only loads and uses learned weights; it does not learn.

## Shared workflow

Run from `robotics/vlm/tiny_vlm/`:

```bash
make setup       # shared .venvs/vlm; CPU PyTorch if missing
make dataset     # train.txt, test.txt and sample.ppm
make generate    # initialize actual model weights, not training
make inspect     # layer names, parameter shapes, trained status
make build       # C++17; no external SDK
make run         # optional: see untrained predictions
make train       # 50 epochs, update both checkpoint formats
make inspect
make run
make test
```

If the shared environment is already installed, `make setup` reuses it. `make generate` does not overwrite an existing checkpoint pair. `make train` resumes from saved model weights if repeated, but resets AdamW optimizer state; this is not exact optimizer-state resume. Override `EPOCHS=100` for more training. `make clean` removes this lab's generated dataset, checkpoint, native weights and build; back up trained weights first if you want to keep them.

## Dataset

There are 384 training images (1,152 question/answer rows) and 96 independently generated held-out images (288 rows). Every image contains one colored square or cross on a noisy dark background; the shape appears in one of four patches, with brightness and pixel offsets varied. Every image gets three questions. All color/shape/side combinations occur in both splits, but the exact images differ. This is a synthetic in-distribution test, not evidence of real-world image understanding or generalization to novel categories.

`dataset/train.txt` and `dataset/test.txt` have one row per question: question ID, answer ID, 192 integers in HWC RGB order. Normalization divides pixels by 255. `dataset/sample.ppm` is a viewable 8x8 PPM image for test row 0. Use an image viewer with nearest-neighbor zoom.

## Saved artifacts

| File | Purpose |
|---|---|
| `model/tiny_vlm.pt` | PyTorch state_dict + trained flag; architecture lives in tiny.py |
| `model/tiny_vlm.txt` | Versioned, named tensor export of the same parameters for C++ |
| `dataset/train.txt` | Training rows |
| `dataset/test.txt` | Held-out rows |
| `dataset/sample.ppm` | Example image from held-out row 0 |

The text file begins `TINY_VLM_V1 0` (untrained) or `TINY_VLM_V1 1` (training has run), followed by `tensor_name count value...` per tensor. Float32 values are serialized with nine significant digits in PyTorch row-major order. Native code validates expected names, lengths and finite values; its known layer dimensions come from the C++ architecture, not the text file. This is an educational weight format, **not** a portable computation graph or GGUF. Use only trusted checkpoints. The two files form a pair; keep them together. `make test` verifies equivalence after training.

## Experiment

```bash
make run MODE=python PROMPT=color SAMPLE=0
make run MODE=cpp PROMPT=color SAMPLE=0
make run MODE=all PROMPT=shape SAMPLE=0
make run MODE=all PROMPT=position SAMPLE=0
make run MODE=all SAMPLE=17
```

`PROMPT` is exactly one of the three supported lowercase question tokens, not unrestricted text. `SAMPLE` chooses a zero-based test row (0–287). Without a prompt override, the row's original question is used. Both programs print the predicted tokens and raw logits for both decoding steps. C++ has no PyTorch dependency; it uses the exported weights and the same RGB input values.

## Verification

`make test` requires trained weights and a compiled binary. It checks CTest, no exact image overlap, greedy answer and EOS parity on all 288 rows, sampled raw logits (absolute tolerance 5e-4, relative tolerance 1e-4), and at least 90% held-out exact accuracy. Results can vary with PyTorch version and platform. This dataset is fixed for learning; after experimenting with hyperparameters, use a new untouched split for an independent final assessment.

## Source walkthrough

- `create_dataset.py`: synthetic image and question pairs.
- `tiny.py`: model architecture, serialization, vocabulary and data loader.
- `create_model.py`: deterministic random initialization.
- `train_model.py`: teacher forcing, loss, optimizer and weight export.
- `inspect_model.py`: print every trainable tensor and its dimensions.
- `inference.py`: PyTorch inference and logits.
- `main.cpp`: direct C++ inference, patching, linear layers, stable softmax and token decoding.
- `test_model.py`: Python/C++ numerical comparison and held-out evaluation.

## Exercises

1. Compare logits before and after training. Why do random weights not understand images?
2. Ask three questions about the same sample. Change `SAMPLE` and repeat.
3. Inspect `vision.weight` and `projector.weight`. Trace shape changes through the network.
4. Train for one epoch from a fresh model, then continue. Compare held-out accuracy.
5. Add another shape, update vocabulary and the C++ architecture, and regenerate/retrain from scratch.
6. Later, export this trained architecture to a portable runtime as a separate integration project.
