from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T
path = Path(__file__).resolve().parents[1]/'model/ros2_integration.onnx'
g = h.make_graph([h.make_node('ReduceMean',['image'],['rgb_mean'],axes=[2,3],keepdims=0)], 'RGBMean', [h.make_tensor_value_info('image',T.FLOAT,[1,3,32,32])], [h.make_tensor_value_info('rgb_mean',T.FLOAT,[1,3])])
m = h.make_model(g,ir_version=8,opset_imports=[h.make_opsetid('',13)],producer_name='EmbeddedSystemsLab')
onnx.checker.check_model(m,full_check=True)
path.parent.mkdir(exist_ok=True); onnx.save(m,path); print(path)
