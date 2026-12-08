from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]/'build/vla_artifacts'
for color in ('red','blue'):
    a,b=[np.loadtxt(root/f'{lang}_{color}.csv',delimiter=',',skiprows=1) for lang in ('python','cpp')]
    assert a.shape==b.shape==(300,5)
    np.testing.assert_allclose(a,b,atol=2e-4,rtol=2e-4)
    print(color,'trajectory parity passed')
