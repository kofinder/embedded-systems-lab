#!/usr/bin/env python3
"""Integration smoke test: no MuJoCo installation or display required."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

source = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / 'workspace'
    shutil.copytree(source, root, ignore=shutil.ignore_patterns('build', '__pycache__'))
    env = dict(os.environ)
    for key in ('MUJOCO_HOME','MUJOCO_PKG','MUJOCO_PYTHON','MAKEFLAGS','MFLAGS','MAKEOVERRIDES','LESSON','MODE','PROFILE','OUTPUT','MODEL'):
        env.pop(key, None)
    def make(*args, cwd=root, expected=0):
        p = subprocess.run(['make', '--no-print-directory', *args], cwd=cwd, env=env, capture_output=True, text=True)
        assert p.returncode == expected, (args,p.returncode,p.stdout,p.stderr)
        return p.stdout
    assert 'pendulum' in make('list')
    for name in sorted(p.parent.name for p in root.glob('*/lesson.mk')):
        assert 'XML structure OK' in make('check', f'LESSON={name}')
    result = make('analyze','LESSON=pendulum',expected=2)
    assert '[PASS] Controller equation' in result and '[FAIL] Target tracking' in result
    make('new','LESSON=test_robot','TEMPLATE=pendulum')
    assert not (root/'test_robot/results/pd.csv').exists()
    make('new','LESSON=test_robot',expected=2)
    make('check',cwd=root/'test_robot')
    # Mock GUI executables: verify argument and working directory, not rendering.
    mock = Path(tmp)/'mock-gui'
    mock.write_text('#!/bin/bash\nprintf "%s\\n" "$PWD" "$@"\n')
    mock.chmod(0o755)
    env['MUJOCO_STUDIO']=str(mock)
    env['PLOTJUGGLER']=str(mock)
    assert str(root/'pendulum/models/robot.xml') in make('studio','LESSON=pendulum')
    out=make('plot',cwd=root/'pendulum')
    assert '-d' in out and str(root/'pendulum/results/pd.csv') in out
    # Mock CMake and compiled simulation to exercise record success/failure.
    cmake=Path(tmp)/'cmake'
    cmake.write_text('#!/bin/bash\nexit 0\n'); cmake.chmod(0o755)
    env['PATH']=str(Path(tmp))+os.pathsep+env['PATH']
    build=root/'build/test_robot'; build.mkdir(parents=True)
    (build/'CMakeCache.txt').touch(); (build/'Makefile').touch()
    robot=build/'robot_sim'
    robot.write_text('#!/bin/bash\necho diagnostic\necho time,value\necho 0,1\necho 0.1,2\n')
    robot.chmod(0o755)
    make('record','OUTPUT=test.csv',cwd=root/'test_robot')
    csv=root/'test_robot/results/test.csv'
    assert csv.read_text()=='time,value\n0,1\n0.1,2\n'
    make('analyze','OUTPUT=test.csv','PROFILE=generic',cwd=root/'test_robot')
    robot.write_text('#!/bin/bash\necho time,value\necho 0,3\necho 0.1,4\nexit 1\n')
    make('record','OUTPUT=test.csv',cwd=root/'test_robot',expected=2)
    assert csv.read_text()=='time,value\n0,1\n0.1,2\n'
    make('clean',cwd=root/'test_robot')
    assert not build.exists() and csv.exists()
print('PASS: lesson discovery, XML checks, baseline analysis, scaffold, mock GUI launch, CSV recording, failure preservation, clean')
