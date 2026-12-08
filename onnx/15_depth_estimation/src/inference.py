import os,time
import numpy as np
import onnxruntime as ort
from pipeline import ROOT, preprocess, read_image, save_result, validate_depth
folder=ROOT/'build/depth_artifacts'
session=ort.InferenceSession(str(ROOT/'model/depth_estimation.onnx'),providers=['CPUExecutionProvider'])
for tag,path in [('sample',ROOT/'data/sample.png')]+([('custom',os.environ['DEPTH_IMAGE'])] if os.environ.get('DEPTH_IMAGE') else []):
    image=read_image(path); x=preprocess(image)
    if tag=='sample': np.testing.assert_allclose(x,np.fromfile(folder/'reference_input.f32',dtype='<f4').reshape(x.shape),atol=1e-5,rtol=1e-5)
    for _ in range(2): session.run(['depth'],{'image':x})
    times=[]
    for _ in range(5):
        t=time.perf_counter(); y=session.run(['depth'],{'image':x})[0]; times.append((time.perf_counter()-t)*1000)
    validate_depth(y)
    if tag=='sample': np.testing.assert_allclose(y,np.fromfile(folder/'pytorch_sample.f32',dtype='<f4').reshape(y.shape),atol=.01,rtol=.002)
    save_result(folder,'python_'+tag,image,y)
    print(tag,'relative range',float(y.min()),float(y.max()),'median inference ms',np.median(times))
