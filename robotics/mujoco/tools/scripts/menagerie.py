#!/usr/bin/env python3
"""Manage a shared upstream Menagerie checkout and model-aware project scaffolds."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
URL = 'https://github.com/google-deepmind/mujoco_menagerie.git'
GROUPS = {
    'bipeds': 'agility_cassie',
    'humanoids': 'unitree_g1 unitree_h1 robotis_op3',
    'mobile_manipulators': 'google_robot hello_robot_stretch',
    'quadrupeds': 'unitree_a1 unitree_go1 unitree_go2 anybotics_anymal_b anybotics_anymal_c google_barkour_v0 google_barkour_vb boston_dynamics_spot',
    'hands': 'shadow_hand robotiq_2f85 wonik_allegro',
    'arms': 'franka_emika_panda franka_fr3 universal_robots_ur5e universal_robots_ur10e kuka_iiwa_14 ufactory_xarm7 rethink_robotics_sawyer ufactory_lite6 trossen_vx300s trossen_wx250s aloha unitree_z1',
    'drones': 'skydio_x2 bitcraze_crazyflie_2',
    'biomechanical': 'flybody ms_human_700',
}
CATALOG = {name: group for group, names in GROUPS.items() for name in names.split()}
VALID = r'[A-Za-z0-9][A-Za-z0-9_-]*'

def checkout():
    p = Path(os.environ.get('MENAGERIE_DIR') or ROOT/'third_party/mujoco_menagerie').expanduser()
    return (ROOT/p).resolve() if not p.is_absolute() else p.resolve()

def git(*args, cwd=None):
    return subprocess.check_output(['git', *args], cwd=cwd, text=True).strip()

def setup():
    dest = checkout()
    ref = os.environ.get('MENAGERIE_REF', '').strip()
    if dest.exists():
        if not (dest/'.git').exists():
            raise ValueError(f'{dest} exists but is not a Git checkout; refusing to overwrite')
        sha = git('rev-parse', 'HEAD', cwd=dest)
        if ref and sha != ref and git('rev-parse', '--verify', ref, cwd=dest) != sha:
            raise ValueError('Existing checkout is at a different revision; select it manually or use another MENAGERIE_DIR')
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        # Clone to a temporary sibling so a failed download never becomes a usable checkout.
        with tempfile.TemporaryDirectory(prefix='.menagerie-', dir=dest.parent) as temp:
            work = Path(temp)/'checkout'
            subprocess.run(['git','clone','--depth','1',URL,str(work)], check=True)
            if ref:
                subprocess.run(['git','fetch','--depth','1','origin',ref], cwd=work, check=True)
                subprocess.run(['git','checkout','--detach','FETCH_HEAD'], cwd=work, check=True)
            work.rename(dest)
        sha = git('rev-parse','HEAD',cwd=dest)
    print(f'Menagerie checkout: {dest}\nCommit: {sha}')
    print('No automatic updates. Save the commit SHA with your experiments.')

def model_dir(name):
    if not re.fullmatch(VALID, name):
        raise ValueError('Invalid model ID')
    base = checkout()
    directory = base/name
    if not directory.is_dir():
        raise ValueError(f'Model directory missing: {directory}\nRun make menagerie-setup or set MENAGERIE_DIR to your existing checkout.')
    return directory

def candidates(directory):
    paths = []
    for path in sorted(directory.glob('*.xml')):
        try:
            if ET.parse(path).getroot().tag == 'mujoco':
                paths.append(path)
        except (OSError, ET.ParseError):
            pass
    return paths

def read_config(project):
    config = json.loads((project/'menagerie.json').read_text())
    return config['model_id'], config.get('scene', '')

def resolve(project):
    name, default = read_config(project)
    directory = model_dir(name)
    scene = os.environ.get('MENAGERIE_SCENE') or default
    if scene:
        path = (directory/scene).resolve()
        if not path.is_relative_to(directory.resolve()) or not path.is_file() or path.suffix != '.xml':
            raise ValueError(f'Invalid scene {scene!r} in {directory}')
        return path
    if (directory/'scene.xml').is_file():
        return directory/'scene.xml'
    paths = candidates(directory)
    scenes = [p for p in paths if p.stem.startswith('scene') and 'mjx' not in p.stem.lower()]
    if len(scenes) == 1:
        return scenes[0]
    native = [p for p in paths if 'mjx' not in p.stem.lower()]
    if len(native) == 1:
        return native[0]
    raise ValueError(f'No unambiguous default scene for {name}. Run make menagerie-scenes; choose MENAGERIE_SCENE=<file.xml>. Available: ' + ', '.join(p.name for p in paths))

def create(name, model, template='03_joint_control', scene=''):
    if not all(re.fullmatch(VALID, v) for v in (name, model, template)):
        raise ValueError('Invalid project, model or template name')
    if model not in CATALOG:
        model_dir(model)  # allow future upstream models once installed
    if not (ROOT/'lessons'/template/'lesson.mk').is_file():
        raise ValueError(f'Unknown reference lesson: {template}')
    dst = ROOT/'projects'/name
    if dst.exists() or dst.is_symlink():
        raise ValueError(f'Refusing to overwrite {dst}')
    with tempfile.TemporaryDirectory(prefix='.new-', dir=dst.parent) as temp:
        stage = Path(temp)/'project'
        shutil.copytree(ROOT/'templates/menagerie', stage)
        (stage/'menagerie.json').write_text(json.dumps({'model_id':model,'scene':scene,'reference_lesson':template,'upstream':URL}, indent=2)+'\n')
        (stage/'README.md').write_text(f'''# {name}

Model: [{model}](https://github.com/google-deepmind/mujoco_menagerie/tree/main/{model})  
Category: {CATALOG.get(model,'additional model')}  
Reference lesson: [ {template} ](../../lessons/{template}/README.md)

This is a model-aware starter, not a port of the reference lesson controller.
The original MJCF and assets are read in place from the shared Menagerie checkout.
Read its README and LICENSE before use or redistribution.

```bash
make menagerie-scenes
make model-path
make studio
make inspect
make record MODE=passive
make plot MODE=passive
make analyze MODE=passive
```

`make inspect` reports joint and actuator mappings, gains, biases and control limits.
Passive mode preserves model defaults (zero ctrl from reset, which can still command servos).
`MODE=keyframe` starts from keyframe 0 with its authored commands; no feedback policy is added.
A robot can fall or move unexpectedly. Neither mode is a locomotion, balancing, flight or grasp controller.
The generic validator checks finite numeric telemetry and timestamps only.
Implement a robot-specific controller in `src/main.cpp` after inspecting actuator semantics.
Use `MENAGERIE_SCENE=variant.xml` to select an upstream variant, or `MODEL=/absolute/path/scene.xml` for your own model.
See [Menagerie integration](../../docs/menagerie.md).
''')
        (stage/'models').mkdir()
        (stage/'models/README.md').write_text('Models are resolved in place from the shared checkout using ../menagerie.json. Do not copy only scene.xml; assets and includes are required. Store custom models here if needed and pass MODEL=models/scene.xml.\n')
        stage.rename(dst)
    print(f'Created projects/{name} -> {model}')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    p = parser.add_subparsers(dest='command',required=True)
    for command in ('setup','version','list','create-all'):
        p.add_parser(command)
    for command in ('resolve','scenes'):
        a=p.add_parser(command); a.add_argument('project',type=Path)
    a=p.add_parser('create'); a.add_argument('name'); a.add_argument('model'); a.add_argument('template',nargs='?',default='03_joint_control'); a.add_argument('--scene',default='')
    args=parser.parse_args()
    if args.command=='setup': setup()
    elif args.command=='version': print(git('rev-parse','HEAD',cwd=checkout()))
    elif args.command=='list':
        for group, names in GROUPS.items():
            print(f'{group}:'); print('\n'.join('  '+n for n in names.split()))
        print(f'{len(CATALOG)} gallery models')
    elif args.command=='create-all':
        for name in CATALOG:
            if (ROOT/'projects'/name).exists(): print(f'Skip existing: {name}')
            else: create(name,name)
    elif args.command=='create': create(args.name,args.model,args.template,args.scene)
    elif args.command=='resolve': print(resolve(args.project))
    elif args.command=='scenes':
        name,_=read_config(args.project)
        directory=model_dir(name)
        print('\n'.join(p.name for p in candidates(directory)))

if __name__=='__main__':
    try: main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Menagerie: {exc}')
