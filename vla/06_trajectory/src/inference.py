"""Trajectory computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,6)
    x,y,tx,ty,b,n=a
    if not (all(0<=z<=1 for z in a[:4]) and b>0 and 0<=n<=100 and n==int(n)): raise ValueError('invalid trajectory')
    out=[x,y]; steps=0
    while max(abs(tx-x),abs(ty-y))>1e-9 and steps<n:
        x+=clip(tx-x,b); y+=clip(ty-y,b); out.extend([x,y]); steps+=1
    return out+[steps,int(max(abs(tx-x),abs(ty-y))<=1e-9)]

if __name__=="__main__": output(compute(read(__file__)))
