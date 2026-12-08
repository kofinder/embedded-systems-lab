"""Policy computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,6)
    x,y,tx,ty,k,b=a
    if not (all(0<=z<=1 for z in a[:4]) and k>=0 and b>0): raise ValueError('invalid policy inputs')
    # gain applies to error; second vector uses the expanded linear mapping
    return [clip(k*(tx-x),b),clip(k*(ty-y),b),clip(-k*x+k*tx,b),clip(-k*y+k*ty,b)]

if __name__=="__main__": output(compute(read(__file__)))
