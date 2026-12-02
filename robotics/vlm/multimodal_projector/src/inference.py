from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==16, "Unexpected fixture size"
vision=x[:4].reshape(2,2); weight=x[4:10].reshape(2,3); bias=x[10:13]
emit(np.concatenate([vision@weight+bias,x[13:16].reshape(1,3)],axis=0))
