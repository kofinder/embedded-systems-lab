
from pathlib import Path

import onnx
from onnx import numpy_helper


MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "models"
    / "linear.onnx"
)

model = onnx.load(str(MODEL_PATH))

print("=== MODEL INFORMATION ===")
print("Producer:", model.producer_name)
print("Graph:", model.graph.name)
print("IR version:", model.ir_version)

print("\n=== INPUTS ===")

for value in model.graph.input:
    print(value)

print("\n=== OUTPUTS ===")

for value in model.graph.output:
    print(value)

print("\n=== OPERATORS ===")

for node in model.graph.node:
    print("Name:", node.name)
    print("Operator:", node.op_type)
    print("Inputs:", list(node.input))
    print("Outputs:", list(node.output))
    print("--------------------")

print("\n=== MODEL PARAMETERS ===")

for tensor in model.graph.initializer:
    print(
        tensor.name,
        "=",
        numpy_helper.to_array(tensor)
    )

print("\n=== VALIDATION ===")

onnx.checker.check_model(model)

print("Model is valid.")
