"""Synthetic image+instruction+action training examples. Split at episode level."""
import hashlib
import json
import random
from pathlib import Path
from .vision import Thing, W, H, render, detect
from .language import parse
from .grounding import ground

ACTIONS=['LEFT','RIGHT','UP','DOWN','HOLD']

def oracle(dx,dy,threshold=.05):
    if abs(dx)<=threshold and abs(dy)<=threshold: return 'HOLD'
    if abs(dx)>=abs(dy): return 'RIGHT' if dx>=0 else 'LEFT'
    return 'DOWN' if dy>=0 else 'UP'


def features(robot_xy, target_xy, color):
    dx=(target_xy[0]-robot_xy[0])/W
    dy=(target_xy[1]-robot_xy[1])/H
    return [dx,dy,abs(dx),abs(dy),int(color=='red'),int(color=='blue'),1]


def generate(n=240, seed=17):
    rng=random.Random(seed); out=[]
    for i in range(n):
        # Object positions intentionally well separated for deterministic color segmentation.
        red=(rng.randint(9,35),rng.randint(9,50))
        blue=(rng.randint(45,70),rng.randint(9,50))
        frame=render([Thing('r','red',*red,5),Thing('b','blue',*blue,5)])
        color=rng.choice(('red','blue'))
        inst=parse(f'move toward the {color} ball')
        target=ground(detect(frame),inst)
        robot_xy=(rng.randint(0,W-1),rng.randint(0,H-1))
        feat=features(robot_xy,(target.cx,target.cy),color)
        out.append({'id':f'sample-{i:04d}', 'episode_id':f'ep-{i//5:03d}',
                    'instruction':inst.raw,'observation':{'image_width':W,'image_height':H,
                    'robot_xy':list(robot_xy),'detections':[d.to_dict() for d in detect(frame)]},
                    'features':feat,'action':oracle(feat[0],feat[1])})
    return out


def write_jsonl(path,records):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w') as f:
        for rec in records: f.write(json.dumps(rec,sort_keys=True)+'\n')
    return path

def read_jsonl(path):
    with Path(path).open() as f:
        return [json.loads(line) for line in f if line.strip()]

def split(records):
    buckets={'train':[],'val':[],'test':[]}
    for r in records:
        # Hash episode, not sample, to avoid trajectory leakage.
        slot=int(hashlib.sha256(r['episode_id'].encode()).hexdigest()[:8],16)%10
        buckets['train' if slot<7 else ('val' if slot<8 else 'test')].append(r)
    return buckets

def validate_record(r):
    needed={'id','episode_id','instruction','observation','features','action'}
    missing=needed-r.keys()
    if missing:return f'missing fields {sorted(missing)}'
    if r['action'] not in ACTIONS:return 'unknown action'
    if len(r['features'])!=7:return 'invalid feature length'
    if any(not isinstance(v,(int,float)) or abs(v)>1.1 for v in r['features']):return 'feature outside expected range'
    return None
