import numpy as np

def preprocess(data, height, width, step, encoding):
    if encoding not in ('rgb8','bgr8') or (height,width)!=(32,32) or step<width*3 or len(data)!=height*step:
        raise ValueError('Expected 32x32 rgb8/bgr8 with valid row stride')
    a=np.frombuffer(bytes(data),dtype=np.uint8).reshape(height,step)[:,:width*3].reshape(height,width,3)
    if encoding=='bgr8': a=a[:,:,::-1]
    return np.ascontiguousarray(a.transpose(2,0,1)[None],dtype=np.float32)/np.float32(255)

def verify(y):
    y=np.asarray(y)
    if y.shape!=(1,3) or not np.isfinite(y).all() or np.any(y< -1e-5) or np.any(y>1.00001):
        raise ValueError('Invalid model output')
    return y
