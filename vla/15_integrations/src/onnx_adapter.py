"""Optional integration with the tiny policy exported in lesson 13; no actuation."""
import argparse
from pathlib import Path
from lab import scene, observe

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path, default=Path(__file__).resolve().parents[2]/'13_tiny_vla/model/policy.onnx')
    p.add_argument('--instruction', choices=['pick red','pick blue'], default='pick red')
    args=p.parse_args()
    import numpy as np
    import onnxruntime as ort
    session=ort.InferenceSession(str(args.model),providers=['CPUExecutionProvider'])
    x=np.asarray([observe(scene(),args.instruction,[0,0])],dtype=np.float32)
    y=session.run(['action'],{'observation':x})[0]
    if y.shape!=(1,2) or not np.isfinite(y).all(): raise ValueError('invalid action')
    print('raw proposal:',y.tolist())
    print('bounded simulation proposal:',np.clip(y,-1/7,1/7).tolist())
if __name__=='__main__': main()
