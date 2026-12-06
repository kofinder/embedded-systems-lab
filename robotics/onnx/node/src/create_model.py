"""Lesson 03: create a graph of connected NodeProto instances."""
from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/node.onnx'

def create_model():
    inputs = [h.make_tensor_value_info('X', T.FLOAT, [2, 3]),
              h.make_tensor_value_info('B', T.FLOAT, [3])]
    outputs = [h.make_tensor_value_info('Y', T.FLOAT, [2, 3])]

    # Each call creates a NodeProto, not a new operator definition.
    # Values are linked by their names. Z is consumed by two nodes.
    n1 = h.make_node('Add', ['X', 'B'], ['Z'], name='AddOffsetNode',
                     doc_string='Broadcast B across the rows of X.')
    n2 = h.make_node('Mul', ['Z', 'B'], ['M'], name='ScaleNode')
    n3 = h.make_node('Add', ['M', 'Z'], ['R'], name='MergeNode')
    n4 = h.make_node('Relu', ['R'], ['Y'], name='ActivationNode')
    # Producers precede consumers. Only Y is a public graph output.
    graph = h.make_graph([n1, n2, n3, n4], 'NodeGraph', inputs, outputs)
    model = h.make_model(graph, producer_name='ONNXNodeLab',
                         opset_imports=[h.make_opsetid('', 13)], ir_version=8)
    onnx.checker.check_model(model, full_check=True)
    model = onnx.shape_inference.infer_shapes(model, strict_mode=True)
    onnx.checker.check_model(model, full_check=True)
    return model

if __name__ == '__main__':
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    model = create_model()
    onnx.save(model, str(MODEL))
    print(f'Saved {MODEL} ({len(model.graph.node)} nodes)')