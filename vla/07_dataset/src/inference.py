"""Dataset computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,None)
    n=a[0]
    if n!=int(n) or not 1<=n<=10000 or len(a)!=1+5*n: raise ValueError('invalid record count')
    groups=[[],[]]
    for i in range(int(n)):
        e,x,y,tx,ty=a[1+5*i:6+5*i]
        if not 0<=e<=1e9 or e!=int(e) or not all(0<=z<=1 for z in (x,y,tx,ty)): raise ValueError('invalid record')
        groups[int(e)%2].append((tx-x,ty-y))
    if not all(groups): raise ValueError('empty split')
    return [len(g) for g in groups]+[sum(row[j] for row in g)/len(g) for g in groups for j in range(2)]

if __name__=="__main__": output(compute(read(__file__)))
