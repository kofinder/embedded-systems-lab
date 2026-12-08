"""Strict text fixtures for independent numerical lessons."""
from pathlib import Path
import math

def path_for(entry):
    root=Path(entry).resolve().parents[1]
    return root/'model'/(root.name.split('_',1)[1] if root.name[:2].isdigit() and root.name[2]=='_' else root.name)

def fixture(entry): return path_for(entry).with_suffix('.txt')
def read(entry):
    values=[float(x) for x in fixture(entry).read_text().split()]
    if not values or not all(math.isfinite(x) for x in values): raise ValueError('invalid numeric fixture')
    return values

def clip(x,b): return max(-b,min(b,x))
def validate(a,n=None):
    if not a or (n is not None and len(a)!=n) or not all(math.isfinite(x) for x in a): raise ValueError('invalid input shape or value')
def output(a):
    validate(a)
    print(' '.join(format(x,'.12g') for x in a))
