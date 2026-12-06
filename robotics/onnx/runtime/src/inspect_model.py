"""Inspect the original graph, runtime environment, and saved optimized graphs."""
from pathlib import Path
import onnx
import onnxruntime as ort

ROOT = Path(__file__).resolve().parents[1]

def describe(path):
    model = onnx.load(str(path))
    print(f'\n{path.name}: {path.stat().st_size} bytes, {len(model.graph.node)} nodes')
    print('IR:', model.ir_version, 'opsets:', [(o.domain or 'ai.onnx', o.version) for o in model.opset_import])
    for node in model.graph.node:
        print(f'  {node.name}: {node.domain or "ai.onnx"}::{node.op_type} {list(node.input)} -> {list(node.output)}')
    for value in list(model.graph.input) + list(model.graph.output):
        t = value.type.tensor_type
        dims = [d.dim_value if d.HasField('dim_value') else d.dim_param or '?' for d in t.shape.dim]
        print(f'  {value.name}: {onnx.TensorProto.DataType.Name(t.elem_type)} {dims}')

if __name__ == '__main__':
    print('ONNX:', onnx.__version__, 'ORT:', ort.__version__)
    print('Available providers:', ort.get_available_providers())
    describe(ROOT / 'model/runtime.onnx')
    paths = sorted((ROOT / 'build/runtime_artifacts').glob('optimized_*.onnx'))
    for path in paths:
        describe(path)
    if not paths:
        print('Run make run MODE=python to generate optimized graphs.')
