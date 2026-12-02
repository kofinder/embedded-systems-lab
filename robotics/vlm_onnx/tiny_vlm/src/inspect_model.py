from collections import Counter
import onnx
from shared import MODEL
m=onnx.load(MODEL); onnx.checker.check_model(m)
print('Opsets:',[(x.domain or 'ai.onnx',x.version) for x in m.opset_import])
for kind,values in [('input',m.graph.input),('output',m.graph.output)]:
    for v in values:
        t=v.type.tensor_type
        print(kind,v.name,onnx.TensorProto.DataType.Name(t.elem_type),[d.dim_value or d.dim_param for d in t.shape.dim])
print('Operators:',dict(Counter(n.op_type for n in m.graph.node)))
print('Initializers:')
for t in m.graph.initializer: print(t.name,list(t.dims))
