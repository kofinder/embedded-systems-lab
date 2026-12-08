from pathlib import Path
import argparse,csv
import numpy as np
from pipeline import TASKS,ReferencePlant,episode,expert
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--reference',action='store_true');args=p.parse_args()
    if args.reference:
        factory=ReferencePlant;predict=expert;mode='reference'
    else:
        import mujoco,onnxruntime as ort
        m=mujoco.MjModel.from_xml_path(str(ROOT/'data/robot.xml'))
        if (m.nq,m.nv,m.nu)!=(1,1,1) or abs(m.opt.timestep-.002)>1e-10: raise RuntimeError('physics contract')
        options=ort.SessionOptions();options.intra_op_num_threads=1
        s=ort.InferenceSession(str(ROOT/'model/intelligent_robot.onnx'),options,providers=['CPUExecutionProvider'])
        def predict(x):
            y=s.run(['action'],dict(zip(('image','language','state'),x)))[0]
            if y.shape!=(1,1) or y.dtype!=np.float32: raise ValueError('output contract')
            return float(y.item())
        class Plant:
            def __init__(self): self.d=mujoco.MjData(m)
            q=property(lambda self: self.d.qpos[0]);v=property(lambda self: self.d.qvel[0]);time=property(lambda self: self.d.time)
            def step(self,a):
                self.d.ctrl[0]=a
                for _ in range(5): mujoco.mj_step(m,self.d)
            def stop(self): self.d.ctrl[0]=0
        factory=Plant;mode='mujoco'
    out=ROOT/'build/capstone_artifacts'/mode;out.mkdir(parents=True,exist_ok=True)
    ok=True
    with (out/'python_summary.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['task','status','final_q','final_v','steps'])
        for task in TASKS:
            plant=factory();status,rows=episode(task,plant,predict)
            with (out/f'python_{task[0]}.csv').open('w') as t:
                tw=csv.writer(t);tw.writerow(['time','q','v','target','torque']);tw.writerows(rows)
            w.writerow([task[0],status,plant.q,plant.v,len(rows)])
            print(task[0],status,plant.q,len(rows));ok &= status==task[-1]
    if not ok: raise SystemExit('acceptance failed')
if __name__=='__main__':main()
