from pathlib import Path
import onnx
from onnx import TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/io.onnx'


def inspect_value(value):
    if not value.type.HasField('tensor_type'):
        print(f'{value.name}: non-tensor type')
        return
    tensor = value.type.tensor_type
    if not tensor.HasField('shape'):
        print(f'{value.name}: {T.DataType.Name(tensor.elem_type)} unknown rank')
        return
    dims = []
    kinds = []
    for dim in tensor.shape.dim:
        if dim.HasField('dim_value'):
            dims.append(dim.dim_value)
            kinds.append('fixed')
        elif dim.HasField('dim_param'):
            dims.append(dim.dim_param)
            kinds.append('symbolic')
        else:
            dims.append(None)
            kinds.append('unknown')
    print(f'{value.name}: {T.DataType.Name(tensor.elem_type)} {dims}; '
          f'rank={len(dims)}; dimensions={kinds}')


def main():
    model = onnx.load(str(MODEL))
    onnx.checker.check_model(model, full_check=True)
    print(f'Graph: {model.graph.name}; IR: {model.ir_version}')
    print('Opsets:', [(o.domain or 'ai.onnx', o.version) for o in model.opset_import])
    for title, values in [('Graph inputs', model.graph.input),
                          ('Intermediate specifications', model.graph.value_info),
                          ('Graph outputs', model.graph.output)]:
        print(f'\n=== {title} ===')
        for value in values:
            inspect_value(value)
    print('\n=== Node ports ===')
    for node in model.graph.node:
        print(f'{node.name}: {node.op_type} {list(node.input)} -> {list(node.output)}')
    print('\n=== Raw ValueInfoProto for X ===')
    print(model.graph.input[0])
    print('\n=== Additional shape examples (not graph inputs) ===')
    for name, shape in [('fixed', [2, 3]), ('anonymous', [None, 3]),
                        ('scalar', []), ('empty_vector', [0]), ('unknown_rank', None)]:
        inspect_value(onnx.helper.make_tensor_value_info(name, T.FLOAT, shape))


if __name__ == '__main__':
    main()
