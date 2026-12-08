"""Lesson 09: intentionally include redundant work for optimizer experiments."""
from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/runtime.onnx'

def create_model():
    x = h.make_tensor_value_info('X', T.FLOAT, ['N', 3])
    y = h.make_tensor_value_info('Y', T.FLOAT, ['N', 2])
    weights = [h.make_tensor('W', T.FLOAT, [3, 2], [1, -1, 2, 0, -1, 2]),
               h.make_tensor('B0', T.FLOAT, [2], [0.25, -0.25]),
               h.make_tensor('B1', T.FLOAT, [2], [0.25, -0.25])]
    nodes = [h.make_node('Identity', ['X'], ['I'], name='RedundantIdentity'),
             h.make_node('Add', ['B0', 'B1'], ['B'], name='ConstantBias'),
             h.make_node('MatMul', ['I', 'W'], ['Z'], name='Linear'),
             h.make_node('Add', ['Z', 'B'], ['A'], name='Bias'),
             h.make_node('Relu', ['A'], ['Y'], name='Activation')]
    graph = h.make_graph(nodes, 'RuntimeGraph', [x], [y], initializer=weights)
    model = h.make_model(graph, ir_version=8, opset_imports=[h.make_opsetid('', 13)],
                         producer_name='EmbeddedSystemsLab', model_version=1)
    model = onnx.shape_inference.infer_shapes(model, check_type=True, strict_mode=True)
    onnx.checker.check_model(model, full_check=True)
    return model

if __name__ == '__main__':
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(create_model(), str(MODEL))
    print('Saved:', MODEL)
