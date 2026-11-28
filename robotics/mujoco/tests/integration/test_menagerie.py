#!/usr/bin/env python3
"""Test integration with synthetic XML and mock GUI/build executables."""
import json, os, shutil, subprocess, tempfile, importlib.util
from pathlib import Path
SOURCE = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory(prefix='menagerie-test-') as tmp:
    temp = Path(tmp)
    root = temp/'workspace'
    shutil.copytree(SOURCE, root, ignore=shutil.ignore_patterns('build','artifacts','__pycache__','.git','third_party'))
    checkout = temp/'model checkout'; checkout.mkdir()
    env = dict(os.environ)
    for k in ('MAKEFLAGS','MFLAGS','MAKEOVERRIDES','PROJECT','LESSON','MODE','MODEL','MODEL_ID','TEMPLATE','PROFILE','OUTPUT','RESULTS_DIR','MENAGERIE_DIR','MENAGERIE_REF','MENAGERIE_SCENE','MUJOCO_HOME','MUJOCO_PKG','MUJOCO_PYTHON','MUJOCO_STUDIO','PLOTJUGGLER'):
        env.pop(k,None)
    env['MENAGERIE_DIR'] = str(checkout)
    def make(*args,cwd=root,ok=True):
        p=subprocess.run(['make','--no-print-directory',*args],cwd=cwd,env=env,capture_output=True,text=True,timeout=30)
        assert (p.returncode==0)==ok,(args,p.returncode,p.stdout,p.stderr)
        return p.stdout.strip()
    projects=[p.parent for p in (root/'projects').glob('*/menagerie.json')]
    assert len(projects)==33
    os.environ["MENAGERIE_DIR"] = str(checkout)
    spec = importlib.util.spec_from_file_location("test_model_resolver", root/"tools/scripts/menagerie.py")
    resolver = importlib.util.module_from_spec(spec); spec.loader.exec_module(resolver)
    for p in projects:
        cfg=json.loads((p/'menagerie.json').read_text())
        directory=checkout/cfg['model_id']; directory.mkdir()
        (directory/'scene.xml').write_text('<mujoco><include file="robot.xml"/></mujoco>')
        (directory/'robot.xml').write_text('<mujoco/>')
        assert resolver.resolve(p)==directory/'scene.xml'
    assert 'XML structure OK' in make('check','PROJECT=unitree_go2')
    assert '33 gallery models' in make('menagerie-list')
    assert make('menagerie-projects').count('Skip existing:')==33
    cassie=root/'projects/agility_cassie'; directory=checkout/'agility_cassie'
    (directory/'scene_variant.xml').write_text('<mujoco/>')
    assert 'scene_variant.xml' in make('menagerie-scenes',cwd=cassie)
    assert make('model-path','MENAGERIE_SCENE=scene_variant.xml',cwd=cassie)==str(directory/'scene_variant.xml')
    make('model-path','MENAGERIE_SCENE=../unitree_g1/scene.xml',cwd=cassie,ok=False)
    (cassie/'models/custom.xml').write_text('<mujoco/>')
    assert make('model-path','MODEL=models/custom.xml',cwd=cassie)==str(cassie/'models/custom.xml')
    make('new','PROJECT=agility_cassie',ok=False)
    make('new','PROJECT=my_go2','MODEL_ID=unitree_go2','TEMPLATE=10_quadruped')
    assert make('model-path','PROJECT=my_go2')==str(checkout/'unitree_go2/scene.xml')
    shutil.rmtree(cassie)
    make('new','PROJECT=agility_cassie','TEMPLATE=03_joint_control')
    assert make('model-path','PROJECT=agility_cassie')==str(directory/'scene.xml')
    (directory/'scene.xml').unlink(); (directory/'scene_other.xml').write_text('<mujoco/>')
    make('model-path','PROJECT=agility_cassie',ok=False)
    (directory/'scene.xml').write_text('<mujoco/>')
    mock=temp/'mock-gui'; mock.write_text('#!/bin/bash\nprintf "%s\\n" "$PWD" "$@"\n'); mock.chmod(0o755)
    env['MUJOCO_STUDIO']=env['PLOTJUGGLER']=str(mock)
    assert make('studio','PROJECT=agility_cassie').splitlines()==[str(temp),str(directory/'scene.xml')]
    cmake=temp/'cmake'; cmake.write_text('#!/bin/bash\nexit 0\n'); cmake.chmod(0o755)
    env['PATH']=str(temp)+os.pathsep+env['PATH']
    build=root/'build/projects/agility_cassie'; build.mkdir(parents=True)
    exe=build/'robot_sim'; exe.write_text('#!/bin/bash\n[[ -f "$1" ]] || exit 2\nif [[ "$2" == inspect ]]; then echo "INSPECT $1"; exit; fi\n[[ "$2" == passive ]] || exit 2\nprintf "time,contacts,q_0_joint_0\\n0,0,0\\n0.01,0,0.1\\n"\n'); exe.chmod(0o755)
    assert make('inspect',cwd=cassie)=='INSPECT '+str(directory/'scene.xml')
    make('record',cwd=cassie)
    csv=cassie/'results/passive.csv'; assert csv.is_file()
    assert '[PASS]' in make('analyze',cwd=cassie)
    assert make('plot',cwd=cassie).splitlines()[-2:]==['-d',str(csv)]
    subprocess.run(['git','init','-q',str(checkout)],check=True)
    subprocess.run(['git','-C',str(checkout),'-c','user.name=Test','-c','user.email=test@example.invalid','commit','--allow-empty','-qm','fixture'],check=True)
    sha=make('menagerie-version'); assert len(sha)==40
    assert sha in make('menagerie-setup')
    assert sha in make('menagerie-setup',f'MENAGERIE_REF={sha}')
    make('menagerie-setup','MENAGERIE_REF=nonexistent-ref',ok=False)
print('PASS: 33 gallery scaffolds, model resolution, scene selection, safe generation, mock GUI/build/record/analysis, revision reuse')
