"""VLM-style expected output and cross-language parity, no NumPy required."""
import math
import subprocess
import sys
from pathlib import Path
lab, app, model = map(Path, sys.argv[1:])
def run(args):
    return [float(v) for v in subprocess.check_output(args, text=True).split()]
a = run([sys.executable, str(lab / 'src/inference.py')])
b = run([str(app), str(model)])
expected = [float(v) for v in (lab / 'expected.txt').read_text().split()]
for label, left, right in [('Python/reference', a, expected), ('C++/reference', b, expected), ('Python/C++', a, b)]:
    if len(left) != len(right) or not all(math.isclose(x, y, rel_tol=1e-6, abs_tol=1e-7) for x,y in zip(left,right)):
        raise AssertionError((label, left, right))
print('PASS: Python and C++ agree with the default fixture reference.')
