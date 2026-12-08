from pathlib import Path
import csv, os
import numpy as np
import mujoco, onnxruntime as ort
from policy import observe, decode, GRID, PROMPTS
root=Path(__file__).resolve().parents[1]
s=ort.InferenceSession(str(root/'model/vla_integration.onnx'),providers=['CPUExecutionProvider'])
m=mujoco.MjModel.from_xml_path(str(root/'data/robot.xml'))
assert (m.nq,m.nv,m.nu)==(1,1,1)
out=root/'build/vla_artifacts';out.mkdir(parents=True,exist_ok=True)
for prompt in PROMPTS:
    d=mujoco.MjData(m); target=float(GRID[3 if prompt==PROMPTS[0] else 17])
    with (out/('python_'+prompt.split()[-1]+'.csv')).open('w') as f:
        w=csv.writer(f);w.writerow(['time','q','v','target','torque'])
        for i in range(300):
            x=observe(3,17,prompt,d.qpos[0],d.qvel[0]); y=s.run(['action'],dict(zip(['image','language','state'],x)))[0]
            if y.shape!=(1,1) or y.dtype!=np.float32: raise RuntimeError('output contract')
            a=decode(y.item());w.writerow([d.time,d.qpos[0],d.qvel[0],target,a]);d.ctrl[0]=a
            for _ in range(5): mujoco.mj_step(m,d)
    print(prompt,d.qpos[0],target)
    if not np.isfinite(d.qpos[0]) or abs(d.qpos[0]-target)>.03: raise RuntimeError('tracking failed')
