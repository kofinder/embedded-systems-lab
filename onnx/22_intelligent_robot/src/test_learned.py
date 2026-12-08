"""Verify actual trained PyTorch policy against simplified reference dynamics."""
import torch
from training import train
from pipeline import TASKS, ReferencePlant, episode
m=train()
def predict(x):
    with torch.no_grad(): return m(*(torch.from_numpy(a) for a in x)).item()
for t in TASKS:
    p=ReferencePlant();s,rows=episode(t,p,predict)
    print(t[0],s,p.q,len(rows))
    if s!=t[-1] or p.ctrl!=0: raise RuntimeError('learned policy acceptance failed')
