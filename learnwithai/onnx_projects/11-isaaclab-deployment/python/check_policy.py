import argparse
from pathlib import Path
import numpy as np
import onnxruntime as ort
p=argparse.ArgumentParser(description="Validate a single-input, single-output FP32 policy against recorded observations/actions")
p.add_argument("model",type=Path);p.add_argument("obs",type=Path);p.add_argument("expected",type=Path)
a=p.parse_args();s=ort.InferenceSession(str(a.model),providers=["CPUExecutionProvider"])
assert len(s.get_inputs())==len(s.get_outputs())==1,"Only feed-forward single I/O policies supported"
i=s.get_inputs()[0];o=s.get_outputs()[0];print(i.name,i.type,i.shape,"->",o.name,o.type,o.shape)
assert i.type==o.type=="tensor(float)" and len(i.shape)==len(o.shape)==2,"Need FP32 rank-2 policy"
x=np.loadtxt(a.obs,dtype=np.float32).reshape(1,-1); ref=np.loadtxt(a.expected,dtype=np.float32).reshape(1,-1)
y=s.run(None,{i.name:x})[0]
assert y.shape==ref.shape
np.testing.assert_allclose(y,ref,atol=1e-4,rtol=1e-4); print("Python parity: PASS",y)
