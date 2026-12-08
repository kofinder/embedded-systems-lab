"""Synthetic visual observation: two colored markers on a one-dimensional image."""
import numpy as np
import torch
from torch import nn

GRID = np.linspace(-1, 1, 21, dtype=np.float32)
PROMPTS = ('move to red', 'move to blue')

def observe(red, blue, instruction, q, v):
    if instruction not in PROMPTS or not np.isfinite([q,v]).all() or abs(q)>1.6 or abs(v)>20:
        raise ValueError('invalid observation')
    if not (0 <= red < 21 and 0 <= blue < 21 and red != blue):
        raise ValueError('invalid markers')
    image = np.zeros((1,2,21), np.float32)
    image[0,0,red]=1; image[0,1,blue]=1
    lang=np.eye(2,dtype=np.float32)[[PROMPTS.index(instruction)]]
    return image, lang, np.array([[q,v]],np.float32)

class Policy(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer('grid',torch.from_numpy(GRID.copy()))
        self.head=nn.Linear(3,1,bias=False)
    def forward(self,image,language,state):
        visual=(image*self.grid).sum(dim=2)
        target=(visual*language).sum(dim=1,keepdim=True)
        return self.head(torch.cat((state,target),dim=1)).clamp(-1,1)

def dataset(seed,n):
    rng=np.random.default_rng(seed)
    red=rng.integers(0,21,n); blue=(red+rng.integers(1,21,n))%21
    choice=rng.integers(0,2,n)
    state=rng.uniform([-1,-2],[1,2],(n,2)).astype(np.float32)
    image=np.zeros((n,2,21),np.float32); image[np.arange(n),0,red]=1; image[np.arange(n),1,blue]=1
    lang=np.eye(2,dtype=np.float32)[choice]
    target=GRID[np.where(choice==0,red,blue)]
    y=np.clip((4*(target-state[:,0])-state[:,1])/2,-1,1)[:,None]
    return tuple(torch.from_numpy(a) for a in (image,lang,state,y))

def train():
    torch.manual_seed(42); torch.set_num_threads(1)
    model=Policy(); opt=torch.optim.Adam(model.parameters(),lr=.03)
    *x,y=dataset(123,4096)
    for _ in range(600):
        loss=(model(*x)-y).square().mean(); opt.zero_grad(); loss.backward(); opt.step()
    *x,y=dataset(456,1024)
    with torch.no_grad(): mse=(model(*x)-y).square().mean().item()
    print('Held-out MSE:',mse,'weights:',model.head.weight.detach().tolist())
    if mse>1e-5: raise RuntimeError('training acceptance failed')
    return model.eval()

def decode(a):
    if not np.isfinite(a) or abs(a)>1.00001: raise ValueError('invalid action')
    return 2*float(np.clip(a,-1,1))
