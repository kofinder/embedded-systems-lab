import numpy as np
KP, KD, LIMIT = 4., 1., 2.

def observation(q, v, target):
    x = np.array([[q, v, target]], dtype=np.float32)
    if not np.isfinite(x).all() or abs(q)>1.6 or abs(target)>1.0:
        raise ValueError('Invalid observation or target')
    return x

def reference(x):
    return float(np.clip((x @ np.array([[-KP],[-KD],[KP]],np.float32))[0,0],-LIMIT,LIMIT))

def validate_action(a):
    if not np.isfinite(a): raise ValueError('Non-finite action')
    return float(np.clip(a,-LIMIT,LIMIT))
