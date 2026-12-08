from pathlib import Path
import numpy as np
m=Path(__file__).resolve().parents[1]/'model'
for name in ('quantization','dynamic_int8','static_qdq','static_qoperator'):
    a=np.loadtxt(m/(name+'_python.txt')); b=np.loadtxt(m/(name+'_cpp.txt'))
    assert a.shape==b.shape==(2048,)
    np.testing.assert_allclose(a,b,rtol=1e-4,atol=1e-4)
    print(name,'Python/C++ parity passed')
