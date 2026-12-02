from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==16, "Unexpected fixture size"
table=x.reshape(4,4); token=0; ids=[]
for _ in range(6):
    token=int(np.argmax(table[token])); ids.append(token)
    if token==3: break
emit(ids)
