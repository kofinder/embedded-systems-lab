from pathlib import Path
import numpy as np
from vla_core import sample_dataset
out=Path(__file__).resolve().parents[1]/'dataset'
out.mkdir(exist_ok=True)
for name,n,seed in [('train',1024,7),('test',256,8)]:
    x,y=sample_dataset(n,seed); np.savez(out/(name+'.npz'),x=x,y=y); print(name,x.shape,y.shape)
