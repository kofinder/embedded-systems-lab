from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/operator.onnx'
OPSET = 13


def create_model():
    inputs = [
        h.make_tensor_value_info('A', T.FLOAT, [2, 3]),
        h.make_tensor_value_info('B', T.FLOAT, [3])
    ]

    # Each node is a sperate expremnt, but not a sequenetial neural network.
    nodes = []
    outputs = []

    def add_demo(op, inputs, output, shape, **attrs):
        nodes.append(h.make_node(op, inputs, [output], name=op + 'Node', **attrs))
        outputs.append(h.make_tensor_value_info(output, T.FLOAT, shape))

    for op in ('Add', 'Sub', 'Mul', 'Div'):
        add_demo(op, ['A', 'B'], op.lower(), [2, 3])
    add_demo('MatMul', ['A', 'B'], 'matmul', [2])
    add_demo('Relu', ['A'], 'relu', [2, 3])
    add_demo('Sigmoid', ['A'], 'sigmoid', [2, 3])
    add_demo('Softmax', ['A'], 'softmax', [2, 3], axis=1)
    add_demo('Reshape', ['A', 'new_shape'], 'reshape', [3, 2])
    add_demo('Transpose', ['A'], 'transpose', [3, 2], perm=[1, 0])
    add_demo('ReduceSum', ['A', 'axes'], 'reduce_sum', [2], keepdims=0)


    constants = [
        h.make_tensor('new_shape', T.INT64, [2], [3, 2]),
        h.make_tensor('axes', T.INT64, [1], [1])
    ]

    graph = h.make_graph(nodes, 'OperatorGraph', inputs, outputs, initializer=constants)
    model = h.make_model(graph, producer_name='ONNXOperatorLab', opset_imports=[h.make_opsetid('', OPSET)], ir_version=8)

    onnx.checker.check_model(model, full_check=True)
    model = onnx.shape_inference.infer_shapes(model)
    onnx.checker.check_model(model, full_check=True)

    return model



if __name__ == '__main__':
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    model = create_model()
    onnx.save(model, str(MODEL))
    print(f'Saved: {MODEL} ({len(model.graph.node)} operator example)')