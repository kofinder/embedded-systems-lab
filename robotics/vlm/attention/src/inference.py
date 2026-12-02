from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==4, "Unexpected fixture size"
a=x.reshape(2,2)
s=a@a.T/np.sqrt(2)
p=np.exp(s-s.max(axis=1,keepdims=True)); p/=p.sum(axis=1,keepdims=True)
emit(p@a)
