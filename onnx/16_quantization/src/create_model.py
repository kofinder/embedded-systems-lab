"""Generate FP32 baseline, dynamic INT8, static QDQ and QOperator variants."""
from pathlib import Path
import numpy as np
import onnx
from onnx import helper as h, numpy_helper as nh, TensorProto as T
from onnxruntime.quantization import (CalibrationDataReader, CalibrationMethod,
    QuantType, QuantFormat, quantize_dynamic, quantize_static)
from onnxruntime.quantization.shape_inference import quant_pre_process
ROOT=Path(__file__).resolve().parents[1]; MODEL=ROOT/'model'
class Reader(CalibrationDataReader):
    def __init__(self, data): self.data=data; self.rewind()
    def rewind(self): self.iterator=iter(self.data)
    def get_next(self):
        x=next(self.iterator,None)
        return None if x is None else {'X':x}

def main():
    MODEL.mkdir(exist_ok=True)
    rng=np.random.default_rng(16)
    w1=rng.normal(0,0.06,(256,256)).astype(np.float32)
    w2=rng.normal(0,0.06,(256,64)).astype(np.float32)
    nodes=[h.make_node('MatMul',['X','W1'],['A'],name='Linear1'),
           h.make_node('Relu',['A'],['H'],name='Activation'),
           h.make_node('MatMul',['H','W2'],['Y'],name='Linear2')]
    graph=h.make_graph(nodes,'QuantizationGraph',[h.make_tensor_value_info('X',T.FLOAT,['N',256])],
        [h.make_tensor_value_info('Y',T.FLOAT,['N',64])],initializer=[nh.from_array(w1,'W1'),nh.from_array(w2,'W2')])
    model=h.make_model(graph,ir_version=8,opset_imports=[h.make_opsetid('',13)],producer_name='EmbeddedSystemsLab')
    model=onnx.shape_inference.infer_shapes(model,strict_mode=True)
    onnx.checker.check_model(model,full_check=True)
    baseline=MODEL/'quantization.onnx'; onnx.save(model,baseline)
    prepared=MODEL/'prepared.onnx'
    quant_pre_process(str(baseline),str(prepared),skip_optimization=True)
    # Independent seeds for calibration and evaluation; bounded synthetic domain.
    cal=np.random.default_rng(160).uniform(-1,1,(64,8,256)).astype(np.float32)
    np.save(MODEL/'calibration.npy',cal)
    quantize_dynamic(str(prepared),str(MODEL/'dynamic_int8.onnx'),weight_type=QuantType.QInt8,per_channel=True,op_types_to_quantize=['MatMul'])
    for name,fmt in [('static_qdq',QuantFormat.QDQ),('static_qoperator',QuantFormat.QOperator)]:
        quantize_static(str(prepared),str(MODEL/(name+'.onnx')),Reader(cal),quant_format=fmt,
            activation_type=QuantType.QUInt8,weight_type=QuantType.QUInt8 if fmt==QuantFormat.QOperator else QuantType.QInt8,
            per_channel=False,calibrate_method=CalibrationMethod.MinMax,op_types_to_quantize=['MatMul'])
    x=np.random.default_rng(161).uniform(-1,1,(32,256)).astype(np.float32)
    y=np.maximum(x@w1,0)@w2
    np.savetxt(MODEL/'eval_input.txt',x.reshape(-1),fmt='%.9g')
    np.savetxt(MODEL/'eval_reference.txt',y.reshape(-1),fmt='%.9g')
    for name in ['quantization','dynamic_int8','static_qdq','static_qoperator']:
        p=MODEL/(name+'.onnx'); onnx.checker.check_model(str(p)); print(p.name,p.stat().st_size,'bytes')
if __name__=='__main__': main()
