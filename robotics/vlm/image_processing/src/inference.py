from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==6, "Unexpected fixture size"
image=x.reshape(1,2,3)
chw=image.transpose(2,0,1)/255.0
emit(chw[None,...])
