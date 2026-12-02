# VLM learning workspace

Learn Vision-Language Models independently of any deployment interchange format, using one shared development workflow and separate topic-specific Python/C++ labs. The layout deliberately mirrors the provided ONNX learning workspace: thin local Makefiles and CMakeLists, shared build and shell infrastructure, and per-lab source and model directories.

## Workspace layout

Place `vlm/` alongside `onnx/` in your existing `robotics/` workspace. A separate shared VLM environment prevents dependency conflicts with other learning projects. The shared setup script creates it once if missing; no lab creates its own venv. The native pretrained runtime uses a shared llama.cpp checkout.

```text
robotics/
├── .venvs/
│   ├── onnx/             # existing, untouched
│   └── vlm/              # one environment for all VLM labs
├── third_party/
│   └── llama.cpp/         # needed only for pretrained C++ inference
├── onnx/                 # existing, untouched
└── vlm/
    ├── common/
    │   ├── project.mk
    │   ├── project.cmake
    │   ├── requirements.txt
    │   ├── lab.py / lab.hpp
    │   ├── verify.py
    │   └── scripts/
    ├── fundamentals/
    │   ├── README.md
    │   ├── Makefile
    │   ├── CMakeLists.txt
    │   ├── expected.txt
    │   ├── model/
    │   └── src/
    │       ├── create_model.py
    │       ├── inspect_model.py
    │       ├── inference.py
    │       └── main.cpp
    └── ...               # same layout for other labs
```

## What is a VLM?

A vision-language model relates visual data to language. A typical generative architecture takes an RGB image and a text prompt; the image processor produces pixel tensors, a vision encoder produces patch features, a projector or connector maps those into the language model's representation, and a language model generates tokens. The architecture varies by model.

```text
Image -> Image processor -> Vision encoder -> Projector --+
                                                          +-> Language model -> Text
Text  -> Tokenizer -> Text embeddings --------------------+
```

Image tensor shapes such as `[B,C,H,W]`, token IDs `[B,T]`, patch embeddings `[B,N,D]`, projected embeddings `[B,N,D_text]`, and logits `[B,T,V]` describe different computations. Real VLMs may use more axes for tiled images and model-specific attention masks. The original toy labs teach individual operations. The new Tiny VLM lab combines them into a trainable end-to-end neural network.

## Learning order

| Lab | Topic | Status |
|---|---|---|
| 01 | [fundamentals](fundamentals/README.md) | Tiny similarity experiment |
| 02 | [image_processing](image_processing/README.md) | HWC to NCHW |
| 03 | [tokenization](tokenization/README.md) | Toy vocabulary |
| 04 | [image_patches](image_patches/README.md) | Patch extraction |
| 05 | [embeddings](embeddings/README.md) | Lookup + position |
| 06 | [attention](attention/README.md) | Scaled dot-product attention |
| 07 | [vision_transformer](vision_transformer/README.md) | Simplified encoder block |
| 08 | [multimodal_projector](multimodal_projector/README.md) | Linear mapping and fusion |
| 09 | [language_model](language_model/README.md) | Toy greedy decoding |
| 10 | [tiny_vlm](tiny_vlm/README.md) | Create, train, save and run a small generative VQA model in Python/C++ |
| 11 | [vlm_inference](vlm_inference/README.md) | SmolVLM Python and C++ launcher; optional camera |
| 12 | [quantization](quantization/README.md) | INT8 example |

## Start with Fundamentals

Requirements: Linux/WSL2, GNU Make, CMake >=3.16, C++17 compiler, Python 3.10–3.12 recommended. From `robotics/` after extracting the ZIP there:

```bash
cd vlm/fundamentals
make setup
make generate
make inspect
make build
make run
make test
```

Only NumPy is required for the first nine labs and quantization. Tiny VLM adds CPU PyTorch for training; pretrained inference has its own optional requirements file; `make setup` from that lab adds CPU PyTorch and TorchVision on a fresh environment, Transformers 4.x and Pillow. Existing compatible torch installations are reused. Setup checks installed requirements with `pip check`. The shared scripts replace inherited `PYTHONPATH` with `vlm/common` and disable the user site; use a separate venv with `include-system-site-packages = false`. To reuse an existing compatible Python environment, pass `VLM_PYTHON=/absolute/path/to/python` to each make command, or export it once. Native C++ fundamentals do not require an external SDK.

| Command | Purpose |
|---|---|
| `make setup` | Install shared dependencies and optional local requirements |
| `make dataset` | Generate Tiny VLM training and test data |
| `make generate` | Create the named local fixture or initialize Tiny VLM weights |
| `make train` | Train Tiny VLM and save both formats |
| `make download` | Download pretrained weights in vlm_inference (MODE=python/cpp/all) |
| `make inspect` | Inspect the fixture |
| `make build` | Compile the lab's C++17 application |
| `make run` | Execute Python then C++ |
| `make run MODE=python` | Run Python only |
| `make run MODE=cpp` | Run C++ only |
| `make test` | CTest plus comparison against default expected values (toy labs) |
| `make clean` | Remove this lab's generated fixture, build and source caches only |

## Shared software architecture

Like the existing workspace, the local Makefile declares `PROJECT_NAME` and includes `../common/project.mk`. Local CMake declares `LAB_NAME` and includes `../common/project.cmake`. Shared scripts resolve and validate the lab from `PROJECT_DIR`, not from their own location. CMake builds `<lab>_demo` in `build/`. Python sources resolve fixture paths relative to their location (the shared `lab.py` uses the entry-point file); C++ receives the fixture path as argv[1]. The shared Make workflow sets `PYTHONPATH` to only the common directory so lab modules can import common helpers without inheriting ROS Python paths. To invoke a Python file directly, set `PYTHONPATH` to the absolute `vlm/common` directory first.

The VLM-specific difference is that foundational fixtures are plain text instead of serialized neural graphs. Tiny VLM saves a PyTorch state_dict and exports identical numerical parameters to a plain-text file that the native C++ implementation loads. This makes each operation transparent and comparable without external runtimes. The real inference lab's text fixture identifies an image and prompt; its pretrained weights can be explicitly downloaded into `model/pretrained/` or fetched automatically by Transformers or llama.cpp. The C++ application launches llama.cpp without shell parsing, rather than linking libmtmd directly.

The `model/` directory is generated data, not a library; `make clean` does not delete downloaded weights, third-party SDKs or the shared Python environment. A foundational fixture is regenerated by `make generate`, not silently on each run. Tiny VLM initialization is non-destructive; `make clean` resets its generated dataset and trained weights. For an edited fixture, `make test` intentionally expects the original values; regenerate to restore the defaults. Avoid placing unrelated files under a generated build directory.

## Train an actual model

```bash
cd ../tiny_vlm   # from fundamentals/
make setup
make dataset
make generate
make inspect
make build
make train
make run
make test
```

The trained model handles synthetic 8×8 images and three fixed question types, not real photos. It uses PyTorch for training and a direct C++17 implementation for inference. See the Tiny VLM README for the architecture and limitations. Then move on to `vlm_inference/` to learn pretrained models.

## Future integration

After completing the labs, add a separate deployment integration project. Learn model export, processor parity, runtime integration and benchmark numerical differences there. This package contains no ONNX files, import statements or runtime dependencies. No model weights are shipped. Start CPU-first and progress to GPU or embedded inference only after the basics.
