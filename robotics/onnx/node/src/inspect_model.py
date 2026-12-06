from collections import defaultdict
from pathlib import Path
import onnx
from onnx import TensorProto, helper

MODEL = Path(__file__).resolve().parents[1] / 'model/node.onnx'


def describe(info):
    t = info.type.tensor_type
    shape = [d.dim_value if d.HasField('dim_value') else
             d.dim_param if d.HasField('dim_param') else '?'
             for d in t.shape.dim] if t.HasField('shape') else 'unknown rank'
    return f'{info.name}: {TensorProto.DataType.Name(t.elem_type)} {shape}'

def main():
    model = onnx.load(str(MODEL))
    onnx.checker.check_model(model, full_check=True)
    g = model.graph
    print(f'Graph: {g.name}; IR: {model.ir_version}')
    print('Opsets:', [(o.domain or 'ai.onnx', o.version) for o in model.opset_import])
    for title, values in [('Graph inputs', g.input), ('Intermediate value_info', g.value_info), ('Graph outputs', g.output)]:
        print(f'\n=== {title} ===')
        for info in values:
            print(describe(info))

    producers = {v.name: 'GRAPH INPUT' for v in g.input}
    for v in g.initializer:
        producers.setdefault(v.name, 'INITIALIZER')
    consumers = defaultdict(list)
    print('\n=== NodeProto instances (serialized topological order) ===')
    for i, node in enumerate(g.node, 1):
        label = f'{i}: {node.name or "(unnamed)"}'
        print(f'\n{label}\n  op_type: {node.op_type}\n  domain: {node.domain or "ai.onnx"}')
        print('  input:', list(node.input))
        print('  output:', list(node.output))
        print('  attribute:', [(a.name, helper.get_attribute_value(a)) for a in node.attribute])
        print('  doc_string:', node.doc_string or '(none)')
        for port, value in enumerate(node.input):
            if value:
                print(f'  input[{port}] {value} <- {producers[value]}')
                consumers[value].append(f'{label} input[{port}]')
        for value in node.output:
            if value:
                producers[value] = label
    for v in g.output:
        consumers[v.name].append('GRAPH OUTPUT')
    print('\n=== Value connectivity ===')
    for value, source in producers.items():
        targets = ', '.join(consumers[value]) or '(unused)'
        print(f'{value}: {source} -> {targets}')
    print(f'\nNode count: {len(g.node)}; initializer count: {len(g.initializer)}')
    print('Structure validation: PASSED')

if __name__ == '__main__':
    main()