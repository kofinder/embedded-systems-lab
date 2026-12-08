"""Simulation-only capstone contracts. No runtime or training dependencies beyond NumPy."""
import numpy as np
PROMPTS=('move to red','move to blue')
GRID=np.linspace(-1,1,21,dtype=np.float32)
# name, red index, blue index, instruction index, fault at step (-1 = none), expected
TASKS=(('red',3,17,0,-1,'SUCCESS'),('blue',3,17,1,-1,'SUCCESS'),('swapped',17,3,0,-1,'SUCCESS'),('missing',3,17,0,10,'FAULT'),('unknown',3,17,2,-1,'FAULT'),('timeout',3,17,1,-1,'TIMEOUT'))
def frame(red,blue,missing=False):
    if not (0<=red<21 and 0<=blue<21 and red!=blue): raise ValueError('marker layout')
    a=np.zeros((1,21,3),np.uint8)
    if not missing: a[0,red,0]=255
    a[0,blue,2]=255
    return a

def perceive(rgb):
    if rgb.shape!=(1,21,3) or rgb.dtype!=np.uint8: raise ValueError('image contract')
    masks=np.stack([np.all(rgb==c,axis=-1)[0] for c in ([255,0,0],[0,0,255])])
    if not np.all(masks.sum(axis=1)==1): raise ValueError('missing or ambiguous marker')
    return masks.astype(np.float32)[None]

def understand(instruction):
    if instruction not in PROMPTS: raise ValueError('unsupported instruction')
    return np.eye(2,dtype=np.float32)[[PROMPTS.index(instruction)]]

def observation(rgb,instruction,q,v):
    if not np.isfinite([q,v]).all() or abs(q)>1.5 or abs(v)>20: raise ValueError('invalid state')
    image=perceive(rgb); lang=understand(instruction)
    target=float((image*GRID*lang[:,:,None]).sum())
    return (image,lang,np.array([[q,v]],np.float32)),target

def decode(action):
    if not np.isfinite(action) or abs(action)>1.00001: raise ValueError('invalid action')
    return float(2*np.clip(action,-1,1))

def expert(x):
    image,lang,state=x
    target=(image*GRID*lang[:,:,None]).sum()
    return float(np.clip(2*(target-state[0,0])-.5*state[0,1],-1,1))

class ReferencePlant:
    """Simplified assumed inertia; explicitly not MuJoCo."""
    q=0.; v=0.; time=0.; ctrl=0.
    def step(self,torque):
        self.ctrl=torque
        for _ in range(5):
            self.v+=(torque-.15*self.v)/.12*.002; self.q+=self.v*.002; self.time+=.002
    def stop(self): self.ctrl=0.

def episode(task,plant,predict):
    name,red,blue,choice,missing,expected=task
    rows=[]; settled=0; status='TIMEOUT'
    try:
        for i in range(1 if name=='timeout' else 300):
            instruction=PROMPTS[choice] if choice in (0,1) else 'unknown'
            x,target=observation(frame(red,blue,i==missing),instruction,plant.q,plant.v)
            torque=decode(predict(x))
            rows.append((plant.time,plant.q,plant.v,target,torque))
            plant.step(torque)
            if not np.isfinite([plant.q,plant.v]).all() or abs(plant.q)>1.5 or abs(plant.v)>20: raise ValueError('post-step state')
            settled=settled+1 if abs(plant.q-target)<=.03 and abs(plant.v)<=.05 else 0
            if settled>=10: status='SUCCESS'; break
    except Exception as e:
        status='FAULT'; print(name,'fault:',e)
    finally: plant.stop()
    return status,rows
