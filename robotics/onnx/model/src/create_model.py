from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/model.onnx'


def create_model():
    x = h.make_tensor_value_info('X', T.FLOAT, ['N', 3])
    y = h.make_tensor_value_info('Y', T.FLOAT, ['N', 2])
    w = h.make_tensor('W', T.FLOAT, [3, 2], [1, -1, 2, 0, -1, 2])
    b = h.make_tensor('B', T.FLOAT, [2], [0.5, -0.5])
    nodes = [
        h.make_node('MatMul', ['X', 'W'], ['Z'], name='Linear'),
        h.make_node('Add', ['Z', 'B'], ['A'], name='Bias'),
        h.make_node('Relu', ['A'], ['Y'], name='Activation'),
    ]
    graph = h.make_graph(nodes, 'ModelGraph', [x], [y], initializer=[w, b],
                         doc_string='A small linear layer followed by ReLU.')
    model = h.make_model(
        graph, ir_version=8, opset_imports=[h.make_opsetid('', 13)],
        producer_name='EmbeddedSystemsLab', producer_version='1.0.0',
        domain='lab.embedded', model_version=1,
        doc_string='Lesson 08: ModelProto fundamentals. Not a trained model.',
    )
    h.set_model_props(model, {
        'lab.embedded.lesson': '08-model',
        'lab.embedded.input_layout': 'N,features',
        'lab.embedded.parameter_origin': 'manual',
    })
    model = onnx.shape_inference.infer_shapes(model, check_type=True, strict_mode=True)
    onnx.checker.check_model(model, full_check=True)
    return model


if __name__ == '__main__':
    model = create_model()
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(model, str(MODEL))
    loaded = onnx.load(str(MODEL))
    onnx.checker.check_model(loaded, full_check=True)
    if loaded != model:
        raise RuntimeError('Serialization round-trip changed ModelProto')
    print(f'Saved {MODEL} ({MODEL.stat().st_size} bytes)')
    print('ModelProto save/load round-trip: PASSED')
