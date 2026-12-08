"""Action head computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,5)
    tx,ty,x,y,k=a
    if not all(0<=z<=1 for z in a[:4]) or k<0: raise ValueError('invalid head inputs')
    return [k*tx-k*x,k*ty-k*y]

if __name__=="__main__": output(compute(read(__file__)))
