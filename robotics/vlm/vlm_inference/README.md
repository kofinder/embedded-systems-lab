# VLM Learning Lab 11 — Pretrained VLM inference

## Learning objective

Run SmolVLM-256M-Instruct on a real image and text prompt with two native runtime ecosystems. The Python example uses Transformers and PyTorch on CPU; the C++ example is a compiled launcher that executes llama.cpp's native multimodal CLI. It does **not** implement the libmtmd API directly; that is a later exercise. Both use the same image and prompt, but weight formats and numerical results differ.

## Python workflow

From this lab, `make setup` creates the shared environment if missing and selects CPU PyTorch wheels for a fresh installation:

```bash
make setup
make generate
make inspect
make run MODE=python
make run MODE=python PROMPT="What color is the square?"
```

The first run downloads model weights (internet required), unless you explicitly download them first. Inspect `pixel_values`, token IDs and other input tensor shapes printed by the example. The model generates tokens until it reaches a stop token or the new-token limit. Generation time excludes loading and preprocessing. An accurate answer to the default picture is a red square and a blue circle; small models may give incorrect answers.

## Explicit pretrained download

```bash
make setup
make download MODE=python  # Transformers weights + processor files
make download MODE=cpp     # Q8_0 GGUF language weights + Q8_0 projector
# or make download MODE=all
```

Weights are stored under `model/pretrained/python/` and `model/pretrained/cpp/`; both backends automatically prefer complete local downloads. `make clean` leaves these downloaded models intact. `VLM_PYTHON_MODEL=/path/to/model` overrides the Python location; `VLM_MODEL` and `VLM_MMPROJ` override the native paths. Without local files, the existing Hub-based runtime loading remains available. Explicit download requires network access and is not the same as model generation or training.

## C++ workflow

From the workspace parent `robotics/`, install a recent llama.cpp checkout (Linux/WSL2; compiler, Git, CMake and libcurl development headers may be required):

```bash
mkdir -p third_party
git clone https://github.com/ggml-org/llama.cpp.git third_party/llama.cpp
cmake -S third_party/llama.cpp -B third_party/llama.cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build third_party/llama.cpp/build --target llama-mtmd-cli --parallel
cd vlm/vlm_inference
make build
make run MODE=cpp
```

If the binary is elsewhere, set `LLAMA_MTMD_CLI=/absolute/path/to/llama-mtmd-cli`. The CLI's `-hf` option downloads the GGUF language weights and matching projector. Alternatively download matching GGUF files yourself and pass **both** `VLM_MODEL=/absolute/path/model.gguf` and `VLM_MMPROJ=/absolute/path/mmproj.gguf` to make. Native inference is CPU-first and uses a greedy token selection configuration. CLI behavior may differ across versions; check `llama-mtmd-cli --help` and record the checkout revision with `git rev-parse HEAD`.

```bash
make run MODE=cpp PROMPT="Which object is on the right?"
make run MODE=all VLM_IMAGE=/absolute/path/photo.jpg PROMPT="Describe the scene."
make test
```

`make test` checks the C++ launcher's argument construction only; it does not download weights or test full VLM inference. Python and C++ outputs are not asserted equal because the model formats and quantization differ. For a real benchmark, time warm runs, use identical prompts and images, and record model format and hardware.

## Source files

- `create_model.py`: creates a PNG and a two-line image/prompt configuration, not model weights.
- `inspect_model.py`: shows image metadata and model IDs.
- `inference.py`: actual Python VLM inference and input tensor inspection.
- `main.cpp`: C++17 launcher of the native multimodal runtime, without shell command interpolation.

## Exercises

1. Ask about shape, color, count, and left/right position.
2. Ask whether a green triangle exists; check for hallucinations.
3. Supply your own camera photo using `VLM_IMAGE`.
4. Compare CPU speed and output quality. Never treat VLM answers as verified robot safety signals.

## References

- [SmolVLM-256M model](https://huggingface.co/HuggingFaceTB/SmolVLM-256M-Instruct)
- [Transformers SmolVLM documentation](https://huggingface.co/docs/transformers/main/en/model_doc/smolvlm)
- [llama.cpp multimodal](https://github.com/ggml-org/llama.cpp/blob/master/tools/mtmd/README.md)
- [Matching GGUF repository](https://huggingface.co/ggml-org/SmolVLM-256M-Instruct-GGUF)

## Optional camera snapshot

Install `requirements-camera.txt` in the shared VLM environment. From this lab:

```bash
../../.venvs/vlm/bin/python -m pip install -r requirements-camera.txt
../../.venvs/vlm/bin/python src/capture.py --output /tmp/vlm-camera.jpg
make run MODE=all VLM_IMAGE=/tmp/vlm-camera.jpg PROMPT="Describe the scene."
```

Camera access requires a real supported device; the snapshot helper is Python-only. Both inference runtimes can consume the saved image. Continuous streaming and direct C++ camera integration are future exercises.
