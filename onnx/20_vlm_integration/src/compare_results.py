import numpy as np
from pipeline import ART,scores
import argparse
p=argparse.ArgumentParser();p.add_argument('--custom',action='store_true');a=p.parse_args()
ref=np.load(ART/'reference.npz')
for name in ['image','text','scores']:
    py=np.loadtxt(ART/f'python_{name}.txt');cpp=np.loadtxt(ART/f'cpp_{name}.txt')
    np.testing.assert_allclose(py,cpp,atol=2e-4,rtol=2e-3)
    if not a.custom:
        expected=np.stack(scores(ref['image'],ref['text'],float(ref['scale'])),axis=1) if name=='scores' else ref[name].squeeze()
        np.testing.assert_allclose(py,expected,atol=2e-4,rtol=2e-3)
print('Parity passed')
