"""Control loop computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,7)
    x,y,tx,ty,b,n,tol=a
    if not (all(0<=z<=1 for z in a[:4]) and b>0 and 0<=n<=100 and n==int(n) and 0<tol<=.1): raise ValueError('invalid loop configuration')
    steps=0
    while max(abs(tx-x),abs(ty-y))>tol and steps<n:
        dx,dy=clip(tx-x,b),clip(ty-y,b)
        x,y=x+dx,y+dy
        if not (0<=x<=1 and 0<=y<=1): raise ValueError('state out of bounds')
        steps+=1
    return [x,y,steps,int(max(abs(tx-x),abs(ty-y))<=tol)]

if __name__=="__main__": output(compute(read(__file__)))
