"""Action space computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,4)
    x,y,bx,by=a
    if not (bx>0 and by>0): raise ValueError('invalid bounds')
    def direction(x,y):
        if x==y==0: return 0
        return (1 if x>0 else 2) if abs(x)>=abs(y) else (4 if y>0 else 3)
    u,v=clip(x,bx),clip(y,by)
    return [u,v,direction(x,y),direction(u,v)]

if __name__=="__main__": output(compute(read(__file__)))
