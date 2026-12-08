from pathlib import Path
import onnx
from onnx import AttributeProto, TensorProto, defs, helper, numpy_helper

MODEL = Path(__file__).resolve().parents[1] / 'model/attribute.onnx'


def value_info(v):
    t = v.type.tensor_type
    dims = [d.dim_value if d.HasField('dim_value') else
            d.dim_param if d.HasField('dim_param') else '?' for d in t.shape.dim]
    return f'{v.name}: {TensorProto.DataType.Name(t.elem_type)} {dims}'

def main():
    model = onnx.load(str(MODEL))
    onnx.checker.check_model(model, full_check=True)
    opsets = {o.domain: o.version for o in model.opset_import}
    print(f'Graph: {model.graph.name}; IR: {model.ir_version}; opsets: {opsets}')
    for label, values in [('Inputs', model.graph.input), ('Outputs', model.graph.output)]:
        print(f'\n=== {label} ===')
        for v in values:
            print(value_info(v))
    print('\n=== Initializers (data, not attributes) ===')
    for t in model.graph.initializer:
        print(t.name, numpy_helper.to_array(t), TensorProto.DataType.Name(t.data_type))
    for node in model.graph.node:
        schema = defs.get_schema(node.op_type, opsets[node.domain], node.domain)
        print(f'\n{node.name}: {node.op_type} (schema v{schema.since_version})')
        print(f'  inputs={list(node.input)} outputs={list(node.output)}')
        explicit = {a.name: a for a in node.attribute}
        for name, spec in sorted(schema.attributes.items()):
            if name in explicit:
                a = explicit[name]
                print(f'  {name} [{AttributeProto.AttributeType.Name(a.type)}] = '
                      f'{helper.get_attribute_value(a)} (explicit)')
            elif spec.default_value.type != AttributeProto.UNDEFINED:
                a = spec.default_value
                print(f'  {name} = {helper.get_attribute_value(a)} (schema default)')
            else:
                print(f'  {name}: not stored ({"required" if spec.required else "optional; see schema"})')
        for name in explicit.keys() - schema.attributes.keys():
            print(f'  Unexpected attribute: {name}')

if __name__ == '__main__':
    main()