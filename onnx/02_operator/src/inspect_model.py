"""Read the model and compare its nodes to the official operator schemas."""
from pathlib import Path
import onnx
from onnx import defs, helper, numpy_helper, TensorProto

MODEL = Path(__file__).resolve().parents[1] / 'model/operator.onnx'


def describe(value):
    t = value.type.tensor_type
    shape = [d.dim_value if d.HasField('dim_value') else
             d.dim_param if d.HasField('dim_param') else '?' for d in t.shape.dim]
    print(f'  {value.name}: {TensorProto.DataType.Name(t.elem_type)} {shape}')


if __name__ == '__main__':
    model = onnx.load(str(MODEL))
    onnx.checker.check_model(model)
    versions = {o.domain: o.version for o in model.opset_import}
    print(f'Graph: {model.graph.name}; IR: {model.ir_version}; opsets: {versions}')
    print('\nGraph inputs:')
    for v in model.graph.input:
        describe(v)
    print('\nInitializers:')
    for v in model.graph.initializer:
        print(f'  {v.name}: {numpy_helper.to_array(v)} ({TensorProto.DataType.Name(v.data_type)})')
    for node in model.graph.node:
        schema = defs.get_schema(node.op_type, versions[node.domain], node.domain)
        print(f'\n=== {node.name}: {schema.name} (schema since_version={schema.since_version}) ===')
        print(f'  Node inputs: {list(node.input)} -> outputs: {list(node.output)}')
        print('  Schema inputs:', [(p.name, p.type_str) for p in schema.inputs])
        print('  Schema outputs:', [(p.name, p.type_str) for p in schema.outputs])
        print('  Supported types:', [(t.type_param_str, list(t.allowed_type_strs)) for t in schema.type_constraints])
        print('  Schema attributes:', list(schema.attributes))
        print('  Node attributes:', {a.name: helper.get_attribute_value(a) for a in node.attribute})
    print('\nGraph outputs:')
    for v in model.graph.output:
        describe(v)
