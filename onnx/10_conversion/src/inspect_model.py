from pathlib import Path
import onnx
from onnx import numpy_helper, helper

PATH = Path(__file__).resolve().parents[1] / "model" / "conversion.onnx"

def main():
    m = onnx.load(PATH)
    onnx.checker.check_model(m, full_check=True)
    print(f"File: {PATH}; {PATH.stat().st_size} bytes")
    print("IR:", m.ir_version, "opsets:", [(o.domain or 'ai.onnx', o.version) for o in m.opset_import])
    print("Producer:", m.producer_name, m.producer_version)
    for label, values in [("Inputs", m.graph.input), ("Outputs", m.graph.output), ("Intermediate specs", m.graph.value_info)]:
        print(label)
        for v in values:
            print(" ", v.name, helper.printable_type(v.type))
    print("Nodes:")
    for node in m.graph.node:
        print(f"  {node.name}: {node.domain or 'ai.onnx'}::{node.op_type} {list(node.input)} -> {list(node.output)}")
        for a in node.attribute:
            print("    ", a.name, helper.get_attribute_value(a))
    print("Initializers:")
    total = 0
    for init in m.graph.initializer:
        a = numpy_helper.to_array(init)
        print(init.name, a.shape, a.dtype, "bytes:", a.nbytes, "\n", a)
        total += a.nbytes
    print("Raw initializer bytes:", total)

if __name__ == "__main__":
    main()
