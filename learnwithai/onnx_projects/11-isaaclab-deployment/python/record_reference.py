"""Import this helper INSIDE the training/play environment, at the policy call.
Provide actual policy input and actual policy output at the exported graph boundary.
Do not use random/zero observations as proof of real robot behavior.
"""
from pathlib import Path
import numpy as np

def record_reference(observation, action, directory):
    folder=Path(directory); folder.mkdir(parents=True,exist_ok=True)
    def array(t):
        if hasattr(t,"detach"): t=t.detach().cpu().numpy()
        v=np.asarray(t,dtype=np.float32)
        if v.ndim!=2 or v.shape[0]<1: raise ValueError("Expected [batch,features]")
        if not np.isfinite(v).all(): raise ValueError("Nonfinite sample")
        return v[0]
    np.savetxt(folder/"obs.txt",array(observation),fmt="%.9g")
    np.savetxt(folder/"expected.txt",array(action),fmt="%.9g")
