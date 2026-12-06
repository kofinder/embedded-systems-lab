from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/io.onnx'


def create_model():
    inputs = [h.make_tensor_value_info('X', T.FLOAT, ['N', 3]),
              h.make_tensor_value_info('B', T.FLOAT, [3]),
              h.make_tensor_value_info('gain', T.FLOAT, [])]
    outputs = [h.make_tensor_value_info('Y', T.FLOAT, ['N', 3]),
               h.make_tensor_value_info('score', T.FLOAT, ['N'])]
    intermediate = h.make_tensor_value_info('Z', T.FLOAT, ['N', 3])
    nodes = [h.make_node('Add', ['X', 'B'], ['Z'], name='OffsetNode'),
             h.make_node('Mul', ['Z', 'gain'], ['Y'], name='GainNode'),
             h.make_node('MatMul', ['Y', 'B'], ['score'], name='ScoreNode')]
    graph = h.make_graph(nodes, 'IOGraph', inputs, outputs,
                         value_info=[intermediate])
    model = h.make_model(graph, producer_name='ONNXIOLab',
                         opset_imports=[h.make_opsetid('', 13)], ir_version=8)
    onnx.checker.check_model(model, full_check=True)
    model = onnx.shape_inference.infer_shapes(model, strict_mode=True)
    onnx.checker.check_model(model, full_check=True)
    return model


if __name__ == '__main__':
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(create_model(), str(MODEL))
    print(f'Saved {MODEL}')
