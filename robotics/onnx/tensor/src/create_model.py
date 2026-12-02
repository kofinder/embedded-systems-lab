"""Create a fixed-shape Identity model and demonstrate TensorProto."""
from pathlib import Path

import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper

MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "tensor.onnx"


def main():
    # Actual tensor data: TensorProto. This is a demonstration, not a weight.
    data = np.arange(1, 7, dtype=np.float32).reshape(2, 3)
    tensor = numpy_helper.from_array(data, name="example")
    print("=== TensorProto (actual data) ===")
    print(tensor)
    np.testing.assert_array_equal(numpy_helper.to_array(tensor), data)

    # ValueInfoProto: describes the model interface; contains no values.
    x = helper.make_tensor_value_info("X", TensorProto.FLOAT, [2, 3])
    y = helper.make_tensor_value_info("Y", TensorProto.FLOAT, [2, 3])
    print("=== ValueInfoProto (input specification) ===")
    print(x)

    # Identity returns X unchanged. The sample tensor above is not embedded.
    node = helper.make_node("Identity", ["X"], ["Y"], name="IdentityNode")
    graph = helper.make_graph([node], "TensorGraph", [x], [y])
    model = helper.make_model(
        graph, producer_name="EmbeddedSystemsLab", producer_version="1.0",
        opset_imports=[helper.make_opsetid("", 13)], ir_version=8,
    )
    model.doc_string = "Tensor lab: float32 [2,3] input and identical output."
    onnx.checker.check_model(model)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(model, str(MODEL_PATH))
    print(f"Saved: {MODEL_PATH}")


if __name__ == "__main__":
    main()
