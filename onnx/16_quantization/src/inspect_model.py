from pathlib import Path
from collections import Counter
import onnx
from onnx import TensorProto
root=Path(__file__).resolve().parents[1]/'model'
for name in ('quantization','dynamic_int8','static_qdq','static_qoperator'):
    p=root/(name+'.onnx'); m=onnx.load(p)
    print('\n',p.name,p.stat().st_size,'bytes')
    print('IR',m.ir_version,'opsets',[(v.domain,v.version) for v in m.opset_import])
    print('operators',Counter((n.domain or 'ai.onnx',n.op_type) for n in m.graph.node))
    print('initializer types',Counter(TensorProto.DataType.Name(t.data_type) for t in m.graph.initializer))
    for t in m.graph.initializer: print(t.name,list(t.dims),TensorProto.DataType.Name(t.data_type))
