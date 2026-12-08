import math, subprocess, sys
from pathlib import Path

expected=list(map(float,Path('expected_output.txt').read_text().split()))

for cmd in ([sys.executable,'src/inference.py'],['./build/lab_demo']):
    actual=list(map(float,subprocess.check_output(cmd,text=True).split()))
    if len(actual)!=len(expected) or not all(math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-8) for a,b in zip(actual,expected)):
        raise SystemExit(f'FAIL {cmd}: {actual} != {expected}')
    print('PASS',*cmd)
