from pathlib import Path
import numpy as np
import onnx
from onnx import helper as h, TensorProto as T, numpy_helper

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
MODELS.mkdir(exist_ok=True)

def value(name, shape, dtype=T.FLOAT):
    return h.make_tensor_value_info(name, dtype, shape)

def init(name, data, dtype=np.float32):
    return numpy_helper.from_array(np.asarray(data, dtype=dtype), name)

def save(filename, nodes, inputs, outputs, initializers=()):
    graph = h.make_graph(nodes, filename, inputs, outputs, list(initializers))
    model = h.make_model(graph, producer_name="onnx-robotics-course",
                         opset_imports=[h.make_opsetid("", 13)], ir_version=9)
    model = onnx.shape_inference.infer_shapes(model)
    onnx.checker.check_model(model)
    path = MODELS / filename
    onnx.save(model, str(path))
    print(f"Generated and validated: {path}")
    return path
