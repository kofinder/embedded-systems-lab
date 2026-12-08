from pathlib import Path
import numpy as np
import onnx
from onnx import helper as h, numpy_helper, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/initializer.onnx'


def create_model():
    # These parameters are chosen manually for learning, not trained.
    W = numpy_helper.from_array(np.array([[1, 2], [3, 4], [5, 6]], dtype=np.float32), name='W')
    B = h.make_tensor(name='B', data_type=T.FLOAT, dims=[2], vals=[0.5, -1.0])
    X = h.make_tensor_value_info('X', T.FLOAT, ['N', 3])
    Y = h.make_tensor_value_info('Y', T.FLOAT, ['N', 2])
    Z = h.make_tensor_value_info('Z', T.FLOAT, ['N', 2])
    nodes = [h.make_node('MatMul', ['X', 'W'], ['Z'], name='LinearNode'),
             h.make_node('Add', ['Z', 'B'], ['Y'], name='BiasNode')]
    # W and B are named values, not graph inputs and not node attributes.
    graph = h.make_graph(nodes, 'InitializerGraph', [X], [Y],
                         initializer=[W, B], value_info=[Z])
    model = h.make_model(graph, producer_name='ONNXInitializerLab',
                         opset_imports=[h.make_opsetid('', 13)], ir_version=8)
    onnx.checker.check_model(model, full_check=True)
    model = onnx.shape_inference.infer_shapes(model, strict_mode=True)
    onnx.checker.check_model(model, full_check=True)
    return model


if __name__ == '__main__':
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(create_model(), str(MODEL))
    print(f'Saved {MODEL}')
