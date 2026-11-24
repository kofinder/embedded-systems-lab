"""CPU-only, educational softmax behavior cloning; NOT a pretrained VLA model."""
import json
import math
import random
from pathlib import Path
from .dataset import ACTIONS


def softmax(z):
    t=max(z); ex=[math.exp(x-t) for x in z]; s=sum(ex)
    return [v/s for v in ex]


def logits(weights,feat):return [sum(w*x for w,x in zip(row,feat)) for row in weights]

def predict(weights,feat):
    p=softmax(logits(weights,feat))
    idx=max(range(len(p)),key=p.__getitem__)
    return ACTIONS[idx],round(p[idx],3)

def train(records,epochs=130,lr=.35,seed=0):
    weights=[[0.0]*7 for _ in ACTIONS]
    rng=random.Random(seed)
    examples=[(r['features'],ACTIONS.index(r['action'])) for r in records]
    for _ in range(epochs):
        rng.shuffle(examples)
        for features,y in examples:
            probs=softmax(logits(weights,features))
            for klass in range(len(weights)):
                delta=(probs[klass]-(klass==y))*lr
                for j,feature in enumerate(features):
                    weights[klass][j] -= delta*feature
    return weights

def accuracy(weights,records):
    return sum(predict(weights,r['features'])[0]==r['action'] for r in records)/max(1,len(records))

def save_weights(path,weights):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps({'model':'toy-softmax-v1','actions':ACTIONS,'weights':weights},indent=2)+'\n')
    return p

def load_weights(path):
    o=json.loads(Path(path).read_text())
    if o.get('model')!='toy-softmax-v1' or o.get('actions')!=ACTIONS: raise ValueError('Wrong policy format')
    w=o['weights']
    if len(w)!=5 or any(len(row)!=7 for row in w): raise ValueError('Wrong policy shape')
    return w
