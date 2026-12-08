from pathlib import Path
import subprocess
from vla_course.util import ROOT

cpp = ROOT / 'projects' / '25_cpp_action_controller' / 'main.cpp'
binfile = ROOT / 'outputs' / 'bin' / 'vla_cpp_controller'
binfile.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(['g++', '-std=c++17', '-O2', '-Wall', '-Wextra', str(cpp), '-o', str(binfile)], check=True)
commands = ['MOVE 0.55 0.5', 'MOVE 0.70 0.5', 'GRIP CLOSE',
            'MOVE 0.75 0.7', 'GRIP OPEN', 'STOP']
payload = '\n'.join(commands) + '\n'
result = subprocess.run([str(binfile)], input=payload, text=True, capture_output=True)
print('Python planned:', commands)
print('C++ response:\n' + result.stdout)
if result.stderr:
    print('C++ errors:\n' + result.stderr)
assert result.returncode == 0
