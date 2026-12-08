from collections import Counter
import onnx
from onnx import numpy_helper
from pipeline import MODEL


def main():
    m = onnx.load(str(MODEL))
    onnx.checker.check_model(m)
    print('Model:', MODEL, 'bytes:', MODEL.stat().st_size)
    print('IR:', m.ir_version, 'opsets:', [(o.domain or 'ai.onnx',o.version) for o in m.opset_import])
    print('Graph:', m.graph.name, 'nodes:', len(m.graph.node))
    for role, values in [('input',m.graph.input),('output',m.graph.output)]:
        for v in values:
            print(role, v.name, onnx.helper.printable_type(v.type))
    print('Operators:', Counter((n.domain or 'ai.onnx',n.op_type) for n in m.graph.node))
    arrays = [numpy_helper.to_array(t) for t in m.graph.initializer]
    print('Initializers:',len(arrays),'elements:',sum(a.size for a in arrays), 'raw bytes:',sum(a.nbytes for a in arrays))
    print('Metadata:', {p.key:p.value for p in m.metadata_props})

if __name__ == '__main__':
    main()
