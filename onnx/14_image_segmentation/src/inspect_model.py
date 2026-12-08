from pathlib import Path
from collections import Counter
import onnx
from onnx import TensorProto
p=Path(__file__).resolve().parents[1]/'model'/'image_segmentation.onnx'
m=onnx.load(p); onnx.checker.check_model(m)
print('Graph:',m.graph.name,'IR:',m.ir_version,'Opsets:',[(o.domain,o.version) for o in m.opset_import])
for kind, ports in [('Input',m.graph.input),('Output',m.graph.output)]:
    for v in ports:
        t=v.type.tensor_type
        print(kind,v.name,TensorProto.DataType.Name(t.elem_type),[d.dim_value if d.HasField('dim_value') else d.dim_param or '?' for d in t.shape.dim])
print('Nodes:',len(m.graph.node),'Initializers:',len(m.graph.initializer),'File bytes:',p.stat().st_size)
print('Operator counts:',Counter(n.op_type for n in m.graph.node))
