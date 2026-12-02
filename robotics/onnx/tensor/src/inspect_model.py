"""Inspect serialized ONNX metadata without executing inference."""
from pathlib import Path
import math

import onnx
from onnx import TensorProto

MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "tensor.onnx"


def inspect_tensor(value):
    t = value.type.tensor_type
    shape = None
    if t.HasField("shape"):
        shape = [d.dim_value if d.HasField("dim_value") else
                 d.dim_param if d.HasField("dim_param") else None
                 for d in t.shape.dim]
    print(f"  Name: {value.name}")
    print(f"  Type: {TensorProto.DataType.Name(t.elem_type)}")
    print(f"  Shape: {shape}")
    print(f"  Rank: {len(shape) if shape is not None else 'unknown'}")
    if shape is not None and all(isinstance(d, int) for d in shape):
        print(f"  Elements: {math.prod(shape)}")


def main():
    model = onnx.load(str(MODEL_PATH))
    onnx.checker.check_model(model)
    print(f"Graph: {model.graph.name}; IR: {model.ir_version}")
    print("Opsets:", [(o.domain or "ai.onnx", o.version) for o in model.opset_import])
    for label, values in [("Inputs", model.graph.input), ("Outputs", model.graph.output)]:
        print(f"=== {label} ===")
        for value in values:
            inspect_tensor(value)
    print("=== Nodes ===")
    for node in model.graph.node:
        print(f"{node.name}: {node.op_type} {list(node.input)} -> {list(node.output)}")
        print("  Attributes:", [a.name for a in node.attribute])
    print("Initializers:", len(model.graph.initializer))


if __name__ == "__main__":
    main()
