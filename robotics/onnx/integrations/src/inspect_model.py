from pathlib import Path
import onnx
from onnx import numpy_helper, helper, TensorProto

path = Path(__file__).resolve().parents[1] / 'model' / 'integrations.onnx'
model = onnx.load(path)
onnx.checker.check_model(model, full_check=True)
print(f'Graph: {model.graph.name}; IR: {model.ir_version}; opsets: {[(x.domain or "ai.onnx", x.version) for x in model.opset_import]}')
for item in model.metadata_props:
    print(f'{item.key}: {item.value}')
for label, values in [('Inputs', model.graph.input), ('Intermediate', model.graph.value_info), ('Outputs', model.graph.output)]:
    print(label)
    for v in values:
        t = v.type.tensor_type
        dims = [d.dim_value if d.HasField('dim_value') else d.dim_param if d.HasField('dim_param') else '?' for d in t.shape.dim]
        print(f'  {v.name}: {TensorProto.DataType.Name(t.elem_type)} {dims}')
for t in model.graph.initializer:
    a = numpy_helper.to_array(t)
    print(f'Initializer {t.name}: {a.tolist()}, bytes={a.nbytes}')
for n in model.graph.node:
    print(f'{n.name}: {n.op_type} {list(n.input)} -> {list(n.output)}; attributes={[(a.name, helper.get_attribute_value(a)) for a in n.attribute]}')
print('Checker: PASSED')
