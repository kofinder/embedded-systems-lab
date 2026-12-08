"""Common learning output tools."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'

def output(path, data):
    dst=OUT/path; dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    return dst

def show(label, value):
    print(f'{label}: {json.dumps(value,sort_keys=True)}')

def ensure_dataset():
    from .dataset import write_jsonl, generate
    p=OUT/'dataset'/'episodes.jsonl'
    if not p.exists():write_jsonl(p,generate())
    return p

def ensure_policy():
    from .dataset import read_jsonl, split
    from .ml import train, save_weights
    p=OUT/'models'/'toy_policy.json'
    if not p.exists():
        data=read_jsonl(ensure_dataset())
        save_weights(p,train(split(data)['train']))
    return p
