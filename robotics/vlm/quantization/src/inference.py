from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==5, "Unexpected fixture size"
scale=np.max(np.abs(x))/127 or 1.0
q=np.clip(np.rint(x/scale),-127,127)
emit(np.concatenate([[scale],q,q*scale]))
