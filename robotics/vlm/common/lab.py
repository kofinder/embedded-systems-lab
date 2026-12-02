from pathlib import Path
import sys
import numpy as np

def model_path():
    lab = Path(sys.argv[0]).resolve().parents[1]
    return lab / 'model' / (lab.name + '.txt')

def read_values():
    return np.loadtxt(model_path(), ndmin=1).ravel()

def emit(values):
    print(' '.join(f'{v:.9g}' for v in np.asarray(values).ravel()))
