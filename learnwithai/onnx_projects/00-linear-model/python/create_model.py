
from pathlib import Path

import onnx
from onnx import helper, TensorProto


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "linear.onnx"


def create_model():

    # 1. Define input tensor
    input_tensor = helper.make_tensor_value_info(
        name="x",
        elem_type=TensorProto.FLOAT,
        shape=[1]
    )

    # 2. Define output tensor
    output_tensor = helper.make_tensor_value_info(
        name="y",
        elem_type=TensorProto.FLOAT,
        shape=[1]
    )

    # 3. Define weight
    weight = helper.make_tensor(
        name="w",
        data_type=TensorProto.FLOAT,
        dims=[1],
        vals=[2.0]
    )

    # 4. Define bias
    bias = helper.make_tensor(
        name="b",
        data_type=TensorProto.FLOAT,
        dims=[1],
        vals=[3.0]
    )

    # 5. Multiplication operation
    mul_node = helper.make_node(
        "Mul",
        inputs=["x", "w"],
        outputs=["intermediate"],
        name="Multiply"
    )

    # 6. Addition operation
    add_node = helper.make_node(
        "Add",
        inputs=["intermediate", "b"],
        outputs=["y"],
        name="Addition"
    )

    # 7. Create computational graph
    graph = helper.make_graph(
        nodes=[mul_node, add_node],
        name="LinearModel",
        inputs=[input_tensor],
        outputs=[output_tensor],
        initializer=[weight, bias]
    )

    # 8. Create ONNX model
    model = helper.make_model(
        graph,
        producer_name="robotics-onnx-lab",
        opset_imports=[
            helper.make_opsetid("", 13)
        ],
        ir_version=9
    )

    # 9. Validate
    onnx.checker.check_model(model)

    # 10. Save
    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    onnx.save(model, str(MODEL_PATH))

    print("=== ONNX MODEL CREATED ===")
    print("Model:", MODEL_PATH)
    print("Graph:", model.graph.name)
    print("IR version:", model.ir_version)
    print("Validation: SUCCESS")


if __name__ == "__main__":
    create_model()
