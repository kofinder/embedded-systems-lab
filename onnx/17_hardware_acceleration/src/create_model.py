from pathlib import Path
import onnx
from onnx import helper as h, TensorProto, numpy_helper
from reference import D, weights
p=Path(__file__).resolve().parents[1]/'model/hardware_acceleration.onnx'
g=h.make_graph([h.make_node('MatMul',['X','W'],['Z'],name='Dense'),h.make_node('Relu',['Z'],['Y'],name='Activation')], 'AccelerationGraph',[h.make_tensor_value_info('X',TensorProto.FLOAT,['N',D])],[h.make_tensor_value_info('Y',TensorProto.FLOAT,['N',D])],[numpy_helper.from_array(weights(),'W')])
m=h.make_model(g,ir_version=8,opset_imports=[h.make_opsetid('',13)],producer_name='EmbeddedSystemsLab')
m=onnx.shape_inference.infer_shapes(m,strict_mode=True)
onnx.checker.check_model(m,full_check=True)
p.parent.mkdir(exist_ok=True); onnx.save(m,p); print(p)
