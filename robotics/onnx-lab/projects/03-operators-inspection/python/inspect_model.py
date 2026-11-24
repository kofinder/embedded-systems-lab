from pathlib import Path
import onnx
from onnx import numpy_helper
p=Path(__file__).resolve().parents[1]/"models/operators.onnx"
m=onnx.load(str(p)); onnx.checker.check_model(m)
print(f"IR={m.ir_version}; opsets={[(o.domain,o.version) for o in m.opset_import]}")
for n in m.graph.node:
    print(n.op_type, list(n.input), "->",list(n.output))
for v in [*m.graph.input,*m.graph.value_info,*m.graph.output]:
    print(v.name, onnx.helper.printable_type(v.type))
for t in m.graph.initializer:
    print(t.name, numpy_helper.to_array(t))
print(onnx.printer.to_text(m))
