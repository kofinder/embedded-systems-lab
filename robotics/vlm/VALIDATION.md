# Validation record

Executed with Linux, CMake, GNU Make, g++, Python and NumPy already installed.

- All eight shared Bash scripts passed `bash -n`.
- All eleven labs successfully generated and inspected their default fixtures and compiled C++17 applications.
- Ten toy labs passed CTest and Python/C++ numerical parity against their expected output.
- Pretrained VLM C++ launcher passed its argument-construction smoke test.
- Fundamentals `make run` for all, Python-only, and C++-only modes passed. Lab-local clean removed its generated artifacts while leaving the attention lab intact.
- All Python sources passed syntax parsing.

Not tested: fresh environment dependency installation, downloading pretrained weights, actual Transformers or llama.cpp VLM inference, llama.cpp compilation, and live camera access. The C++ pretrained lab wraps a native CLI rather than linking libmtmd.

Generated fixtures, compiled programs, build caches, model weights, and shared virtual environments are excluded from the distribution.

## Setup review revision

Reviewed the uploaded workspace and removed generated build files, bytecode and generated model fixtures from the new distribution. All 11 labs regenerated fixtures and compiled; 10 numerical parity tests and the pretrained C++ launcher smoke test passed again. All shared shell scripts passed syntax checks. A fresh shared venv was created successfully by `make setup`; dependency download was intentionally disabled for this bootstrap test, so the subsequent offline NumPy install failed as expected. A separate check confirmed that inherited PYTHONPATH and PYTHONHOME are removed and the user site is disabled. Actual online dependency resolution, full pretrained inference, and the user's local ROS/llama.cpp environment remain unverified.

## Tiny VLM training revision

Validated on Linux with Python, PyTorch 2.10.0+cpu and g++ 14.2.0 (existing dependencies; no package downloads). The default CPU training run used seed 42 for initialization, seed 123 for minibatches, 50 epochs, batch size 64 and AdamW at learning rate 0.003. Training images and held-out images were independently generated with seeds 17 and 93. No exact image overlap was found. All combinations are shared across splits; this is an in-distribution synthetic task, not a real-world benchmark. The architecture was refined using this held-out split, so these scores are development results, not an untouched final test.

- 11,740 trainable parameters, 1,152 training QA rows / 384 images and 288 held-out QA rows / 96 images.
- Training loss: 1.50360 (epoch 1) to 0.00026 (epoch 50).
- Exact answer + EOS accuracy: 288/288 (100%), including each of color, shape and position.
- Python/C++ generated-token parity: 288/288. Maximum absolute difference across sampled logits: 7.62939e-06.
- Tiny VLM CTest, model inspection, repeated non-destructive generation, and Python/C++ run with prompt overrides passed.
- All 11 existing labs passed generate/inspect/build/test regression checks (10 foundational numerical tests and the pretrained launcher smoke test). All 12 C++ lab programs compiled. All Python sources parsed and all shared shell scripts passed bash syntax checks.

The new explicit SmolVLM download command uses Hugging Face Hub with the verified Q8_0 GGUF and matching projector filenames. Online dependency resolution, actual downloads, full pretrained Python/llama.cpp inference and camera hardware remain untested. The Tiny VLM model is not a full ViT or unrestricted chatbot. Training and C++ inference were executed here; training on another PyTorch version/platform may yield different accuracy. No trained weights, generated datasets, build directories or Python caches are distributed. Generate and train on your machine to learn the workflow.
