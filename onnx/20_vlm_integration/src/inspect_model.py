import onnx
from collections import Counter
from pipeline import MODEL
for name in ['vlm_integration','text_encoder']:
    m=onnx.load(MODEL/(name+'.onnx')); onnx.checker.check_model(m)
    print(name, 'IR',m.ir_version,'opsets',[(o.domain,o.version) for o in m.opset_import]); print(Counter(n.op_type for n in m.graph.node))
    for v in [*m.graph.input,*m.graph.output]: print(v.name,onnx.helper.printable_type(v.type))
    print('initializers',len(m.graph.initializer))
