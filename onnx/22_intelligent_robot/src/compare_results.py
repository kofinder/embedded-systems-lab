import argparse,csv
from pathlib import Path
import numpy as np
from pipeline import TASKS
p=argparse.ArgumentParser();p.add_argument('--reference',action='store_true');args=p.parse_args()
root=Path(__file__).resolve().parents[1]/'build/capstone_artifacts'/('reference' if args.reference else 'mujoco')
a,b=[list(csv.DictReader((root/f'{lang}_summary.csv').open())) for lang in ('python','cpp')]
assert len(a)==len(b)==len(TASKS)
for x,y,t in zip(a,b,TASKS):
    assert x['task']==y['task']==t[0] and x['status']==y['status']==t[-1]
    assert x['steps']==y['steps']
    np.testing.assert_allclose([float(x[k]) for k in ('final_q','final_v')],[float(y[k]) for k in ('final_q','final_v')],rtol=2e-4,atol=2e-4)
    if int(x['steps']):
        aa,bb=[np.loadtxt(root/f'{lang}_{t[0]}.csv',delimiter=',',skiprows=1,ndmin=2) for lang in ('python','cpp')]
        np.testing.assert_allclose(aa,bb,rtol=2e-4,atol=2e-4)
    print(t[0],t[-1],'parity passed')
