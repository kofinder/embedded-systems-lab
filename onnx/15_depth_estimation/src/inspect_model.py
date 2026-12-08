import onnx
from collections import Counter
from pipeline import ROOT
p=ROOT/'model/depth_estimation.onnx'
m=onnx.load(p)
print('IR:',m.ir_version,'opsets:',[(x.domain,x.version) for x in m.opset_import])
for v in [*m.graph.input,*m.graph.output]: print(v)
print('Nodes:',len(m.graph.node),'Operators:',Counter(n.op_type for n in m.graph.node))
print('Initializers:',len(m.graph.initializer),'Model bytes:',p.stat().st_size)
