from pathlib import Path
import numpy as np
import onnx
from onnx import helper as h, numpy_helper, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/graph.onnx'


def create_model():
    params = {
        'W1': [[1, 0, -1, 1], [0, 1, 1, 0], [1, -1, 0, 1]],
        'B1': [0, 1, 0, -1],
        'W2': [[1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 1, 0]],
        'B2': [0.5, -0.5, 1],
    }
    weights = [numpy_helper.from_array(np.asarray(v, dtype=np.float32), name=k)
               for k, v in params.items()]
    X = h.make_tensor_value_info('X', T.FLOAT, ['N', 3])
    L = h.make_tensor_value_info('L', T.FLOAT, ['N', 3])
    Y = h.make_tensor_value_info('Y', T.FLOAT, ['N', 3])
    nodes = [
        h.make_node('MatMul', ['X', 'W1'], ['A'], name='HiddenLinear'),
        h.make_node('Add', ['A', 'B1'], ['Z'], name='HiddenBias'),
        h.make_node('Relu', ['Z'], ['H'], name='HiddenActivation'),
        h.make_node('MatMul', ['H', 'W2'], ['Q'], name='OutputLinear'),
        h.make_node('Add', ['Q', 'B2'], ['F'], name='OutputBias'),
        h.make_node('Add', ['F', 'X'], ['L'], name='ResidualMerge'),
        h.make_node('Softmax', ['L'], ['Y'], name='ClassScores', axis=1),
    ]
    # Leave intermediate value_info empty initially to learn shape inference.
    graph = h.make_graph(nodes, 'ResidualGraph', [X], [L, Y], initializer=weights,
                         doc_string='Educational residual network; manually chosen parameters.')
    model = h.make_model(graph, producer_name='ONNXGraphLab', ir_version=8,
                         opset_imports=[h.make_opsetid('', 13)])
    onnx.checker.check_model(model, full_check=True)
    print('Before shape inference:', len(model.graph.value_info), 'intermediate specifications')
    model = onnx.shape_inference.infer_shapes(model, check_type=True, strict_mode=True)
    onnx.checker.check_model(model, full_check=True)
    print('After shape inference:', len(model.graph.value_info), 'intermediate specifications')
    return model


if __name__ == '__main__':
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(create_model(), str(MODEL))
    print(f'Saved {MODEL}')
