# Project 05 — PyTorch training and ONNX export

## Setup (once)
```bash
source ../env.sh
python3 -m venv "$ROBOT_WS/.venvs/onnx-train"
TRAIN_PYTHON="$ROBOT_WS/.venvs/onnx-train/bin/python"
"$TRAIN_PYTHON" -m pip install --upgrade pip
"$TRAIN_PYTHON" -m pip install 'torch>=2.6' --index-url https://download.pytorch.org/whl/cpu
"$TRAIN_PYTHON" -m pip install onnx onnxscript onnxruntime numpy
```
Do not install training packages into Isaac Lab's environment. Network needed for setup. If this folder is copied out of the course, set ROBOT_WS manually instead of sourcing ../env.sh.

## Run
```bash
./run.sh
```
Expect learned weight ~2, bias ~3 and prediction ~13 for x=5. `models/linear.pt` is a PyTorch state dictionary; `models/trained.onnx` is the deployment artifact. Test batch sizes 1 and 3 and compare PyTorch vs ORT outputs. Uses the modern dynamo exporter with symbolic batch.

Reference: https://docs.pytorch.org/docs/stable/onnx.html
