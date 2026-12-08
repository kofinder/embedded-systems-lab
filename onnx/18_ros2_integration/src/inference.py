from pathlib import Path
import numpy as np
import onnxruntime as ort
from pipeline import preprocess,verify
s=ort.InferenceSession(str(Path(__file__).resolve().parents[1]/'model/ros2_integration.onnx'),providers=['CPUExecutionProvider'])
x=preprocess(bytes([0,128,255])*1024,32,32,96,'bgr8')
y=verify(s.run(['rgb_mean'],{'image':x})[0]); np.testing.assert_allclose(y,[[1,128/255,0]],atol=1e-5); print(y)
