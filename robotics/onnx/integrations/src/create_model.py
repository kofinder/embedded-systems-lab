"""Author a deterministic diagnostic model, not a trained controller."""
from pathlib import Path
import numpy as np
import onnx
from onnx import helper as h, TensorProto, numpy_helper

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'model' / 'integrations.onnx'

def main():
    x = h.make_tensor_value_info('X', TensorProto.FLOAT, ['N', 3])
    score = h.make_tensor_value_info('score', TensorProto.FLOAT, ['N', 1])
    peak = h.make_tensor_value_info('peak', TensorProto.FLOAT, ['N', 1])
    w = numpy_helper.from_array(np.array([[.25], [.5], [.25]], dtype=np.float32), 'W')
    nodes = [h.make_node('Abs', ['X'], ['A'], name='Magnitude'),
             h.make_node('MatMul', ['A', 'W'], ['score'], name='WeightedScore'),
             h.make_node('ReduceMax', ['A'], ['peak'], name='PeakError', axes=[1], keepdims=1)]
    graph = h.make_graph(nodes, 'JointDiagnosticGraph', [x], [score, peak], initializer=[w])
    model = h.make_model(graph, ir_version=8, opset_imports=[h.make_opsetid('', 13)],
                         producer_name='EmbeddedSystemsLab', model_version=1)
    h.set_model_props(model, {'lab.contract': 'joint-error-v1', 'lab.feature_order': 'J1,J2,J3',
                             'lab.input_units': 'error_deg/10deg', 'lab.purpose': 'simulated diagnostics only'})
    model = onnx.shape_inference.infer_shapes(model, check_type=True, strict_mode=True)
    onnx.checker.check_model(model, full_check=True)
    PATH.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(model, PATH)
    print(f'Saved {PATH} ({PATH.stat().st_size} bytes)')

if __name__ == '__main__':
    main()
