from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==4, "Unexpected fixture size"
a=x.reshape(2,2)
def norm(t): return (t-t.mean(axis=1,keepdims=True))/np.sqrt(t.var(axis=1,keepdims=True)+1e-5)
n=norm(a); s=n@n.T/np.sqrt(2); p=np.exp(s-s.max(axis=1,keepdims=True)); p/=p.sum(axis=1,keepdims=True)
h=a+p@n
emit(h+np.maximum(norm(h),0))
