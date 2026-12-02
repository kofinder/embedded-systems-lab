from lab import model_path, read_values, emit
import numpy as np
x=read_values()
assert x.size==12, "Unexpected fixture size"
table=x[:6].reshape(3,2)
ids=x[6:8].astype(int)
assert np.all((ids>=0)&(ids<3)) and np.all(ids==x[6:8])
emit(table[ids]+x[8:].reshape(2,2))
