from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parents[1]/'build/simulation_artifacts'
a=np.loadtxt(p/'python.csv',delimiter=',',skiprows=1); b=np.loadtxt(p/'cpp.csv',delimiter=',',skiprows=1)
assert a.shape==b.shape==(300,5)
np.testing.assert_allclose(a[:,[0,3]],b[:,[0,3]],atol=1e-8,rtol=0)
np.testing.assert_allclose(a[:,[1,2,4]],b[:,[1,2,4]],atol=2e-4,rtol=2e-4)
print('Trajectory parity passed; max errors:',np.max(np.abs(a-b),axis=0))
