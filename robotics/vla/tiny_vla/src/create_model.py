from pathlib import Path
import numpy as np
import torch
from policy import Policy
out=Path(__file__).resolve().parents[1]/'model'
out.mkdir(exist_ok=True)
pt,csv=out/'policy.pt',out/'tiny_vla.csv'
if pt.exists() != csv.exists():
    raise RuntimeError('Incomplete model pair; use make clean before initialization')
if pt.exists():
    print('Model already exists; preserving weights. Use make clean to reset.')
else:
    torch.manual_seed(7); model=Policy()
    torch.save(model.state_dict(),pt)
    np.savetxt(csv,np.column_stack((model.head.weight.detach().numpy(),model.head.bias.detach().numpy())),delimiter=',',fmt='%.9g')
    print('Initialized policy.pt and tiny_vla.csv; run make train before inference.')
