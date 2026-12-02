from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==6, "Unexpected fixture size"
image, a, b = x.reshape(3,2)
emit([np.dot(image,t)/(np.linalg.norm(image)*np.linalg.norm(t)) for t in (a,b)])
