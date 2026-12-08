"""Imitation learning computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,None)
    n=a[0]
    if n!=int(n) or not 1<=n<=10000 or len(a)!=2+2*n: raise ValueError('invalid demonstrations')
    pairs=list(zip(a[1:-1:2],a[2:-1:2])); d=sum(x*x for x,y in pairs)
    if d<=1e-12: raise ValueError('unidentifiable weight')
    w=sum(x*y for x,y in pairs)/d
    return [w,w*a[-1],sum((w*x-y)**2 for x,y in pairs)/n]

if __name__=="__main__": output(compute(read(__file__)))
