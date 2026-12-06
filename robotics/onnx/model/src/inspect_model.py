from hashlib import sha256
from pathlib import Path
import onnx
import onnxruntime as ort
from onnx import TensorProto as T, numpy_helper

MODEL = Path(__file__).resolve().parents[1] / 'model/model.onnx'


def describe(value):
    t = value.type.tensor_type
    shape = None if not t.HasField('shape') else [
        d.dim_value if d.HasField('dim_value') else
        d.dim_param if d.HasField('dim_param') else None for d in t.shape.dim]
    return f'{value.name}: {T.DataType.Name(t.elem_type)} {shape}'


if __name__ == '__main__':
    raw = MODEL.read_bytes()
    m = onnx.load(str(MODEL))
    onnx.checker.check_model(m, full_check=True)
    print('=== ModelProto ===')
    for field in ('ir_version', 'model_version', 'producer_name', 'producer_version', 'domain', 'doc_string'):
        print(f'{field}: {getattr(m, field)}')
    print('opset_import:', [(o.domain or 'ai.onnx', o.version) for o in m.opset_import])
    print('metadata_props:')
    for p in m.metadata_props:
        print(f'  {p.key} = {p.value}')
    print('\n=== Installed libraries (not model versions) ===')
    print('onnx:', onnx.__version__, 'onnxruntime:', ort.__version__)
    print('Authoring library IR:', onnx.IR_VERSION, 'default opset:', onnx.defs.onnx_opset_version())
    print('\n=== GraphProto ===')
    print('name:', m.graph.name, 'doc_string:', m.graph.doc_string)
    print('nodes:', len(m.graph.node), 'initializers:', len(m.graph.initializer))
    for label, values in [('Inputs', m.graph.input), ('Intermediate values', m.graph.value_info), ('Outputs', m.graph.output)]:
        print(label + ':')
        for v in values:
            print(' ', describe(v))
    for node in m.graph.node:
        print(f'{node.name}: {node.op_type} {list(node.input)} -> {list(node.output)}')
    for t in m.graph.initializer:
        a = numpy_helper.to_array(t)
        print(f'{t.name}: {a.shape} {a.dtype} {a.nbytes} bytes\n{a}')
    print('\n=== Serialization ===')
    print('File bytes:', len(raw), 'SHA-256:', sha256(raw).hexdigest())
    print('Graph bytes SHA-256:', sha256(m.graph.SerializeToString(deterministic=True)).hexdigest())
    print('Raw parameter bytes:', sum(numpy_helper.to_array(t).nbytes for t in m.graph.initializer))
    print('Local functions:', len(m.functions), 'training info entries:', len(m.training_info))
