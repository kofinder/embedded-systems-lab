<!-- Phase 20 | Folder: 20_vlm_integration | Model: vlm_integration.onnx -->

# Phase 20 — ONNX + VLM: CLIP

## WHAT / WHY / WHEN / WHERE / HOW
CLIP aligns image and language representations. Use it for zero-shot ranking and retrieval, not text generation or actuator control. The lab exports two pretrained encoders and runs them independently with ONNX Runtime. A Python processor produces reusable image and token tensors; native inference does not link PyTorch or Transformers.

## Architecture and contracts
Image -> official CLIPProcessor -> FP32 [1,3,224,224] -> vision ONNX -> [1,512].
Four text prompts -> CLIP tokenizer -> INT64 IDs and attention masks [4,77] -> text ONNX -> [4,512].
Both outputs are projected but not normalized embeddings. L2-normalize each row, compute dot products, multiply by exp(learned logit_scale), then stable softmax over the four prompts. These scores are conditional on the candidate set, not calibrated probabilities. The same image may be ranked differently with different prompts. CLIP does not localize objects or generate text. It is not a safety detector.

The official image processor handles RGB conversion, resize, crop and CLIP-specific normalization; do not reuse ImageNet normalization from MobileNet. Patch size 32 gives 7x7 spatial patches plus a class token. Text uses CLIP's BPE tokenizer with a fixed 77-token padded/truncated sequence. Attention mask distinguishes padding. The exported text encoder uses fixed batch 4; change the generator and runtime contracts together for other batch sizes. A new image or four new prompts does not require export again.

## Setup
Extract this folder into robotics/onnx, alongside common/. Back up existing work first. Linux little-endian x86_64 or ARM64, C++17, compatible native ONNX Runtime SDK. Existing shared venv is robotics/.venvs/onnx. Install a compatible CPU Torch wheel first if necessary (see https://pytorch.org/get-started/locally/). The lab adds transformers 4.x and Pillow; no native OpenCV dependency. Internet and adequate disk/RAM are needed for initial pretrained download/export (hundreds of MB; allow several GB of working space). Model weights are not included. The legacy exporter (dynamo=False) is chosen for fixed-shape simplicity and is deprecated in modern PyTorch; compatibility is not verified here.

```sh
make setup
make generate
make inspect
make build
make run
make test
../../.venvs/onnx/bin/python src/compare_results.py
```

`make generate` downloads openai/clip-vit-base-patch32, saves both graphs, prepared sample inputs, the learned logit scale and PyTorch reference embeddings. `make run` reads prepared inputs, runs both encoders and writes embedding and score reports. Python prints ranked prompts; C++ prints in original prompt order. `compare_results.py` verifies both embeddings and cosine/softmax scores, using atol=2e-4 and rtol=2e-3. These are proposed lab tolerances, not validated model accuracy. `make test` runs native sample/current input inference and independent similarity arithmetic. No actual ONNX execution has been verified in the packaging environment.

## Custom input
```sh
../../.venvs/onnx/bin/python src/prepare_inputs.py --image /path/to/image.jpg --prompts data/prompts.txt
make run
../../.venvs/onnx/bin/python src/compare_results.py --custom
```
Exactly four nonempty UTF-8 prompt lines. `--custom` compares Python and C++ only; PyTorch reference is for the original generated sample. Restore original prepared input by running `src/prepare_inputs.py` without arguments. Run both implementations after any input change; never compare stale output files. No native tokenizer or image decoder is provided; Python preprocessing is an intentional boundary, and prepared tensors can be copied to a native inference host. Binary input files are little-endian contiguous FP32/INT64, not NumPy .npy files. C++ assumes little-endian host. The sample image is documented in data/README.md; no identification is intended.

## Generated artifacts
model/vlm_integration.onnx (vision), model/text_encoder.onnx (text). build/vlm_artifacts/: image.f32, ids.i64, mask.i64, prompts.txt, scale.txt, reference.npz, reference_image.txt, reference_text.txt, python_image.txt, python_text.txt, python_scores.txt, cpp_image.txt, cpp_text.txt, cpp_scores.txt. Score files have cosine and softmax columns, original prompt order. `make clean` removes build and primary model; manually remove model/text_encoder.onnx when cleaning completely. Preserve any generated external-data sidecars if exporter produces them. Regenerate after clean.

## VERIFY independently
```sh
../../.venvs/onnx/bin/python src/test_pipeline.py
g++ -std=c++17 -Wall -Wextra -pedantic src/test_similarity.cpp -o /tmp/vlm_similarity_test
/tmp/vlm_similarity_test
```
Three Python tests and native similarity test passed in packaging environment. Python syntax checked. ONNX, Transformers and native SDK unavailable; weights, exporter and full runtime paths untested.

## EXPERIMENT (15)
1. Run independent tests.
2. Inspect sample RGB and prompt list.
3. Inspect token IDs and masks with NumPy.
4. Count 49 visual patches, compare depth model's patch size.
5. Inspect encoder graphs in Netron.
6. Calculate input/embedding memory manually.
7. Compare reference embeddings against runtime.
8. Calculate cosine for identical, opposite and orthogonal vectors.
9. Multiply an embedding by 2 and verify cosine invariance.
10. Compare softmax with scale 1 vs learned scale.
11. Change all four candidate prompts and run again.
12. Try a different photograph without exporting.
13. Use duplicate prompts and inspect matching scores.
14. Benchmark both encoders independently; cache text embeddings for unchanged prompts.
15. Design a ROS 2 semantic perception node; preserve timestamp and reject uncertain observations. No robot control in this lab.

## Knowledge checks
1. Why two encoders? Different modalities need different feature extraction.
2. Why 512? Shared projection dimension selected by model architecture.
3. Why INT64 IDs? IDs index embedding table, not continuous numerical features.
4. Why attention mask? Distinguish valid tokens from padding.
5. Why L2 normalization? Compare direction rather than magnitude.
6. Why scale? Learned contrastive logit temperature.
7. Why stable softmax? Prevent exponential overflow.
8. Is highest score proof of correctness? No.
9. Does C++ tokenize text? No; it consumes prepared tensors.
10. Does CLIP generate actions? No; VLA requires an action policy and separate validation.

References: https://huggingface.co/docs/transformers/v4.57.2/model_doc/clip ; https://huggingface.co/openai/clip-vit-base-patch32 ; https://onnxruntime.ai/docs/ . Review model card limitations before deployment.
