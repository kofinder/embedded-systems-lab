"""Behavior cloning computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,8)
    w,lr,x1,y1,x2,y2,xv,yv=a
    if not 0<lr<=1: raise ValueError('invalid learning rate')
    loss=((w*x1-y1)**2+(w*x2-y2)**2)/2
    grad=(w*x1-y1)*x1+(w*x2-y2)*x2
    w-=lr*grad
    return [w,w*xv,loss,(w*xv-yv)**2]

if __name__=="__main__": output(compute(read(__file__)))
