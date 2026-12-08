from pathlib import Path
import onnx
m=onnx.load(Path(__file__).resolve().parents[1]/'model/intelligent_robot.onnx')
onnx.checker.check_model(m,full_check=True)
print('IR',m.ir_version,'opsets',m.opset_import)
for v in [*m.graph.input,*m.graph.output]: print(v.name,v.type)
for n in m.graph.node: print(n.op_type,list(n.input),list(n.output))
