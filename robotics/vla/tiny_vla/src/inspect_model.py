from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parents[1]/'model/tiny_vla.csv'
a=np.loadtxt(p,delimiter=','); print('Weights and bias:',a.shape); print(a)
