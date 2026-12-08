"""Pretrained VLA inference computation; see README for the fixture contract."""
from numeric_lab import read, validate, clip, output

def compute(a):
    validate(a,7)
    if not all(-1<=x<=1 for x in a): raise ValueError('normalized action outside bounds')
    return [x*.1 for x in a[:6]]+[int(a[6]>0)]

if __name__=="__main__": output(compute(read(__file__)))
