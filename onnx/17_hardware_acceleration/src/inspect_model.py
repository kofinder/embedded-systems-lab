from pathlib import Path
import onnx
import onnxruntime as ort
p=Path(__file__).resolve().parents[1]/'model/hardware_acceleration.onnx'
m=onnx.load(p); onnx.checker.check_model(m)
print('IR',m.ir_version,'opsets',[(x.domain,x.version) for x in m.opset_import])
print('Graph',m.graph.name,'bytes',p.stat().st_size)
for n in m.graph.node: print(n.name,n.op_type,list(n.input),list(n.output))
for x in m.graph.initializer: print(x.name,list(x.dims),onnx.TensorProto.DataType.Name(x.data_type))
print('ORT',ort.__version__,'available providers',ort.get_available_providers())
