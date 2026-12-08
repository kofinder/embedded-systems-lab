import subprocess
import sys
from pathlib import Path
import numpy as np
lab, app, model = map(Path, sys.argv[1:])


def run(args):
    return np.array([float(v) for v in subprocess.check_output(args, text=True).split()])
a = run([sys.executable, str(lab / 'src/inference.py')])
b = run([str(app), str(model)])
expected = np.loadtxt(lab / 'expected.txt', ndmin=1)
for label, actual in [('Python', a), ('C++', b)]:
    assert actual.shape == expected.shape, (label, actual.shape, expected.shape)
    np.testing.assert_allclose(actual, expected, rtol=1e-6, atol=1e-7, err_msg=label)
np.testing.assert_allclose(a,b,rtol=1e-6,atol=1e-7)
print('PASS: Python and C++ agree with the default fixture reference.')
