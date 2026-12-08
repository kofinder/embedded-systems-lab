import numpy as np
D = 512
BATCHES = (1, 32, 128)
def weights():
    i,j = np.indices((D,D))
    return (((i*7+j*3)%17-8)/128).astype(np.float32)
def sample(n):
    return ((np.arange(n*D).reshape(n,D)%23-11)/16).astype(np.float32)
def reference(x):
    return np.maximum(x @ weights(), 0)
