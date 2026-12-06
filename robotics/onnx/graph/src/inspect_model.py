from collections import defaultdict
from pathlib import Path
import onnx
from onnx import TensorProto, numpy_helper

MODEL = Path(__file__).resolve().parents[1] / 'model/graph.onnx'


def describe(v):
    t = v.type.tensor_type
    shape = None if not t.HasField('shape') else [
        d.dim_value if d.HasField('dim_value') else
        d.dim_param if d.HasField('dim_param') else '?' for d in t.shape.dim]
    return f'{v.name}: {TensorProto.DataType.Name(t.elem_type)} {shape}'


def inspect(model):
    onnx.checker.check_model(model, full_check=True)
    g = model.graph
    print(f'Graph: {g.name}; IR: {model.ir_version}')
    print('Opsets:', [(o.domain or 'ai.onnx', o.version) for o in model.opset_import])
    print('Nodes:', len(g.node), 'Inputs:', len(g.input), 'Outputs:', len(g.output),
          'Initializers:', len(g.initializer), 'Intermediate specs:', len(g.value_info))
    for label, values in [('Inputs', g.input), ('Intermediate specifications', g.value_info), ('Outputs', g.output)]:
        print(f'\n=== {label} ===')
        for v in values:
            print(describe(v))
    print('\n=== Initializers ===')
    total = 0
    for t in g.initializer:
        a = numpy_helper.to_array(t)
        total += a.nbytes
        print(t.name, a.shape, a.dtype, a.tolist())
    print('Raw initializer bytes:', total)
    producer = {v.name: 'GRAPH INPUT' for v in g.input}
    producer.update({v.name: 'INITIALIZER' for v in g.initializer})
    depth = dict.fromkeys(producer, 0)
    consumers = defaultdict(list)
    print('\n=== Topological order ===')
    for i, node in enumerate(g.node, 1):
        inputs = [v for v in node.input if v]
        level = 1 + max((depth[v] for v in inputs), default=0)
        tag = f'{i}: {node.name}'
        print(f'{tag} ({node.op_type}) depth={level}: {list(node.input)} -> {list(node.output)}')
        for port, v in enumerate(node.input):
            if v:
                consumers[v].append(f'{tag} input[{port}]')
        for v in node.output:
            if v:
                producer[v] = tag
                depth[v] = level
    for v in g.output:
        consumers[v.name].append('GRAPH OUTPUT')
    print('\n=== Value connectivity ===')
    for v, source in producer.items():
        print(f'{v}: {source} -> {", ".join(consumers[v]) or "(unused)"}')
    print('Longest public-output dependency depth:', max(depth[v.name] for v in g.output))
    print('Note: graph depth is not a runtime schedule or latency measurement.')


if __name__ == '__main__':
    inspect(onnx.load(str(MODEL)))
