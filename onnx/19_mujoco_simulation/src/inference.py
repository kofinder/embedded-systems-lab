from pathlib import Path
import csv, time, os
import numpy as np
from policy import observation, reference, validate_action
ROOT=Path(__file__).resolve().parents[1]

def main():
    import mujoco
    import onnxruntime as ort
    model=mujoco.MjModel.from_xml_path(str(ROOT/'data/robot.xml'))
    data=mujoco.MjData(model)
    assert (model.nq,model.nv,model.nu)==(1,1,1)
    options=ort.SessionOptions(); options.intra_op_num_threads=1
    session=ort.InferenceSession(str(ROOT/'model/mujoco_simulation.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
    target=float(os.getenv('SIM_TARGET','0.7')); observation(0,0,target)
    out=ROOT/'build'/'simulation_artifacts'; out.mkdir(parents=True,exist_ok=True)
    lat=[]
    with (out/'python.csv').open('w',newline='') as f:
        writer=csv.writer(f); writer.writerow(['time','q','v','target','action'])
        for i in range(300):
            x=observation(data.qpos[0],data.qvel[0],target)
            t=time.perf_counter_ns(); y=session.run(['action'],{'observation':x})[0]; lat.append((time.perf_counter_ns()-t)/1e6)
            if y.shape!=(1,1) or y.dtype!=np.float32: raise ValueError('Invalid output interface')
            a=validate_action(y[0,0]); np.testing.assert_allclose(y[0,0],reference(x),atol=1e-5,rtol=1e-5)
            writer.writerow([data.time,data.qpos[0],data.qvel[0],target,a]); data.ctrl[0]=a
            for _ in range(5): mujoco.mj_step(model,data)
    observation(data.qpos[0],data.qvel[0],target)
    print('final q',data.qpos[0],'target',target,'sim time',data.time,'median inference ms',np.median(lat[10:]))
    if abs(data.qpos[0]-target)>0.03: raise RuntimeError('Tracking acceptance failed')
if __name__=='__main__': main()
