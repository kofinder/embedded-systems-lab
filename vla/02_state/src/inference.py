"""Robot state computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,5)
    x,y,vx,vy,dt = a
    if not (0<=x<=1 and 0<=y<=1 and dt>0): raise ValueError('invalid state or timestep')
    return [x,y,vx,vy,x+vx*dt,y+vy*dt]

if __name__=="__main__": output(compute(read(__file__)))
