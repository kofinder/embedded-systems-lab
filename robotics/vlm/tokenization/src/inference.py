from lab import model_path, read_values, emit
import numpy as np
words = model_path().read_text().split()
vocab={'red':1,'square':2,'blue':3}
emit([vocab.get(t,0) for t in words])
