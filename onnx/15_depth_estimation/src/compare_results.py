import numpy as np
from pipeline import ROOT, SIZE
folder=ROOT/'build/depth_artifacts'
a=np.fromfile(folder/'python_sample.f32',dtype='<f4').reshape(1,SIZE,SIZE)
b=np.fromfile(folder/'cpp_sample.f32',dtype='<f4').reshape(a.shape)
assert np.isfinite(a).all() and np.isfinite(b).all()
np.testing.assert_allclose(a,b,atol=.02,rtol=.004)
print('Cross-language raw depth parity passed; max absolute difference:',np.max(np.abs(a-b)))
