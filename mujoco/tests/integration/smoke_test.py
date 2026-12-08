#!/usr/bin/env python3
"""Exercise workspace commands on a temporary copy with mock GUI/build tools."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

source = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory(prefix='robotics-smoke-') as tmp:
    root = Path(tmp) / 'workspace'
    shutil.copytree(source, root, ignore=shutil.ignore_patterns('build', 'artifacts', '__pycache__', '.git', 'third_party'))
    env = dict(os.environ)
    for key in ('MUJOCO_HOME','MUJOCO_PKG','MUJOCO_PYTHON','MAKEFLAGS','MFLAGS','MAKEOVERRIDES','LESSON','PROJECT','MODE','PROFILE','OUTPUT','MODEL','RESULTS_DIR','PLOTJUGGLER','MUJOCO_STUDIO'):
        env.pop(key, None)
    def make(*args, cwd=root, expected=0):
        p = subprocess.run(['make','--no-print-directory',*args], cwd=cwd, env=env, capture_output=True, text=True, timeout=30)
        assert p.returncode == expected, (args,p.returncode,p.stdout,p.stderr)
        return p.stdout
    entries = sorted((root/'lessons').glob('*/lesson.mk'))
    assert len(entries) >= 12
    listing = make('list')
    assert 'pendulum' in listing
    for entry in entries:
        assert entry.parent.name in listing
        assert 'XML structure OK' in make('check', f'LESSON={entry.parent.name}')
        assert 'XML structure OK' in make('check', cwd=entry.parent)
    project = root/'projects/pendulum'
    assert 'XML structure OK' in make('check','PROJECT=pendulum')
    assert 'XML structure OK' in make('check','LESSON=pendulum')
    # The uploaded baseline fixture is immutable; users may have replaced their local CSV.
    fixture = root/'tests/fixtures/pendulum_pd.csv'
    shutil.copyfile(fixture, project/'results/pd.csv')
    result = make('analyze','PROJECT=pendulum',expected=2)
    assert '[PASS] Controller equation' in result and '[FAIL] Target tracking' in result
    make('new','PROJECT=test_robot','TEMPLATE=03_joint_control')
    robot_project = root/'projects/test_robot'
    assert 'PROFILE = generic' in (robot_project/'lesson.mk').read_text()
    assert not list((robot_project/'results').glob('*.csv'))
    make('new','PROJECT=test_robot',expected=2)
    make('check',cwd=robot_project)
    make('new','LESSON=test_lesson','TEMPLATE=01_free_fall')
    make('check',cwd=root/'lessons/test_lesson')
    # Mock GUI executables: verify argument and working directory, not rendering.
    mock_dir = Path(tmp)/'gui tools'; mock_dir.mkdir()
    mock = mock_dir/'mock-gui'
    mock.write_text('#!/bin/bash\nprintf "%s\\n" "$PWD" "$@"\n')
    mock.chmod(0o755)
    env['MUJOCO_STUDIO']=str(mock)
    env['PLOTJUGGLER']=str(mock)
    out = make('studio','PROJECT=pendulum').splitlines()
    assert out == [str(mock_dir),str(project/'models/robot.xml')]
    out = make('plot',cwd=project).splitlines()
    assert out[-2:] == ['-d',str(project/'results/pd.csv')]
    # Mock build tool and application, not MuJoCo itself.
    cmake=Path(tmp)/'cmake'
    cmake.write_text('#!/bin/bash\nexit 0\n'); cmake.chmod(0o755)
    env['PATH']=str(Path(tmp))+os.pathsep+env['PATH']
    build=root/'build/projects/test_robot'; build.mkdir(parents=True)
    robot=build/'robot_sim'
    robot.write_text('#!/bin/bash\necho diagnostic\necho time,value\necho 0,1\necho 0.1,2\n')
    robot.chmod(0o755)
    make('record','OUTPUT=test.csv',cwd=robot_project)
    csv=robot_project/'results/test.csv'
    assert csv.read_text()=='time,value\n0,1\n0.1,2\n'
    make('analyze','PROJECT=test_robot','OUTPUT=test.csv')
    robot.write_text('#!/bin/bash\necho time,value\necho 0,3\necho 0.1,4\nexit 1\n')
    make('record','OUTPUT=test.csv',cwd=robot_project,expected=2)
    assert csv.read_text()=='time,value\n0,1\n0.1,2\n'
    assert not list(csv.parent.glob('test.csv.*'))
    make('record','OUTPUT=../unsafe.csv',cwd=robot_project,expected=2)
    make('clean',cwd=robot_project)
    assert not build.exists() and csv.exists()
print('PASS: discovery, all XML checks, baseline validation, scaffolding, mock GUI/build/CSV, atomic failure preservation, clean')
