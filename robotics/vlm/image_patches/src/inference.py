from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==16, "Unexpected fixture size"
image=x.reshape(4,4)
patches=image.reshape(2,2,2,2).transpose(0,2,1,3).reshape(4,4)
emit(patches)
