from pathlib import Path
import onnx
from onnx import helper as h, TensorProto as T
p=Path(__file__).resolve().parents[1]/'model'/'mujoco_simulation.onnx'
g=h.make_graph([h.make_node('MatMul',['observation','W'],['raw']),h.make_node('Clip',['raw','lo','hi'],['action'])], 'JointPolicy',[h.make_tensor_value_info('observation',T.FLOAT,[1,3])],[h.make_tensor_value_info('action',T.FLOAT,[1,1])],[h.make_tensor('W',T.FLOAT,[3,1],[-4,-1,4]),h.make_tensor('lo',T.FLOAT,[],[-2]),h.make_tensor('hi',T.FLOAT,[],[2])])
m=h.make_model(g,opset_imports=[h.make_opsetid('',13)],producer_name='EmbeddedSystemsLab',ir_version=8)
m=onnx.shape_inference.infer_shapes(m); onnx.checker.check_model(m,full_check=True)
p.parent.mkdir(exist_ok=True); onnx.save(m,p); print(p)
