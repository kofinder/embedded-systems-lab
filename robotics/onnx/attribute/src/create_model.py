from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/attribute.onnx'

def create_model():
    inputs = [h.make_tensor_value_info('X', T.FLOAT, [2, 3]),
              h.make_tensor_value_info('P', T.FLOAT, [1, 1, 3, 4])]
    # ReduceSum-13 takes axes as a tensor input, not an attribute.
    axes = h.make_tensor('axes', T.INT64, [1], [1])
    nodes = [
        h.make_node('LeakyRelu', ['X'], ['L_default'], name='DefaultAlpha'),
        h.make_node('LeakyRelu', ['X'], ['L_custom'], name='CustomAlpha', alpha=0.2),
        h.make_node('Softmax', ['X'], ['S_rows'], name='RowSoftmax', axis=1),
        h.make_node('Softmax', ['X'], ['S_cols'], name='ColumnSoftmax', axis=0),
        h.make_node('Transpose', ['X'], ['T_same'], name='KeepAxes', perm=[0, 1]),
        h.make_node('Transpose', ['X'], ['T_swap'], name='SwapAxes', perm=[1, 0]),
        h.make_node('ReduceSum', ['X', 'axes'], ['R_keep'], name='KeepDimension', keepdims=1),
        h.make_node('ReduceSum', ['X', 'axes'], ['R_drop'], name='DropDimension', keepdims=0),
        h.make_node('MaxPool', ['P'], ['P_slide'], name='SlidingPool',
                    kernel_shape=[2, 2], strides=[1, 1], pads=[0, 0, 0, 0]),
        h.make_node('MaxPool', ['P'], ['P_stride'], name='StridedPool',
                    kernel_shape=[2, 2], strides=[2, 2], pads=[0, 0, 1, 0]),
    ]
    specs = [('L_default', [2, 3]), ('L_custom', [2, 3]),
             ('S_rows', [2, 3]), ('S_cols', [2, 3]),
             ('T_same', [2, 3]), ('T_swap', [3, 2]),
             ('R_keep', [2, 1]), ('R_drop', [2]),
             ('P_slide', [1, 1, 2, 3]), ('P_stride', [1, 1, 2, 2])]
    outputs = [h.make_tensor_value_info(n, T.FLOAT, s) for n, s in specs]
    graph = h.make_graph(nodes, 'AttributeGraph', inputs, outputs, initializer=[axes])
    model = h.make_model(graph, producer_name='ONNXAttributeLab',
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