"""Action chunking computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,6)
    x,y,tx,ty,b,h=a
    if not (all(0<=z<=1 for z in a[:4]) and b>0 and 1<=h<=100 and h==int(h)): raise ValueError('invalid horizon')
    out=[]
    for _ in range(int(h)):
        dx,dy=clip(tx-x,b),clip(ty-y,b); out.extend([dx,dy]); x+=dx; y+=dy
    return out

if __name__=="__main__": output(compute(read(__file__)))
