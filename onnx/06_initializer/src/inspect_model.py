from pathlib import Path
import onnx
from onnx import numpy_helper, TensorProto as T

MODEL = Path(__file__).resolve().parents[1] / 'model/initializer.onnx'


def describe(value):
    t = value.type.tensor_type
    shape = None if not t.HasField('shape') else [
        d.dim_value if d.HasField('dim_value') else d.dim_param if d.HasField('dim_param') else None
        for d in t.shape.dim]
    print(f'{value.name}: {T.DataType.Name(t.elem_type)} {shape}')


def main():
    model = onnx.load(str(MODEL))
    onnx.checker.check_model(model, full_check=True)
    g = model.graph
    print(f'Graph: {g.name}; IR: {model.ir_version}')
    print('Opsets:', [(op.domain or 'ai.onnx', op.version) for op in model.opset_import])
    for title, items in [('Graph inputs', g.input), ('Intermediate declarations', g.value_info),
                         ('Graph outputs', g.output)]:
        print(f'\n=== {title} ===')
        for item in items:
            describe(item)
    input_names = {v.name for v in g.input}
    total = 0
    print('\n=== Initializers (actual data) ===')
    for tensor in g.initializer:
        arr = numpy_helper.to_array(tensor)
        total += arr.nbytes
        print(f'{tensor.name}: {T.DataType.Name(tensor.data_type)} {list(tensor.dims)}, '
              f'{arr.size} elements, {arr.nbytes} raw bytes')
        print(arr)
        print('  Storage:', 'external' if tensor.data_location == T.EXTERNAL else
              'raw_data' if tensor.HasField('raw_data') else 'typed fields')
        print('  Role:', 'default graph input' if tensor.name in input_names else 'constant')
        print('  Consumers:', [n.name for n in g.node if tensor.name in n.input])
        print('  TensorProto:', tensor)
    print(f'Total initializer payload: {total} bytes (not full file size)')
    print('\n=== Nodes ===')
    for n in g.node:
        print(f'{n.name}: {n.op_type} {list(n.input)} -> {list(n.output)}')


if __name__ == '__main__':
    main()
