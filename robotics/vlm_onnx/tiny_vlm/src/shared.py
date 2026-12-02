"""Deployment contract: NumPy only; no torch required at inference."""
from pathlib import Path
import os
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'model' / 'tiny_vlm.onnx'
VOCAB = ('<bos>', '<eos>', 'color', 'shape', 'position', 'red', 'green', 'blue', 'square', 'cross', 'left', 'right')
QUESTIONS = {'color': 2, 'shape': 3, 'position': 4}
BOS, EOS = 0, 1

def read_rows(path):
    rows = np.loadtxt(path, dtype=np.int64, ndmin=2)
    if rows.shape[1] != 194 or not len(rows):
        raise ValueError('Expected question ID, answer ID, 192 RGB values per row')
    if not (np.isin(rows[:,0], list(QUESTIONS.values())).all() and ((rows[:,1]>=5)&(rows[:,1]<12)).all() and ((rows[:,2:]>=0)&(rows[:,2:]<=255)).all()):
        raise ValueError('Invalid dataset values')
    return rows

def inputs(row):
    return row[2:].astype(np.float32).reshape(1,8,8,3)/np.float32(255), np.array([row[0]], dtype=np.int64)

def sample(rows):
    i = int(os.environ.get('SAMPLE') or '0')
    if not 0 <= i < len(rows):
        raise ValueError('SAMPLE out of range')
    row = rows[i].copy()
    prompt = os.environ.get('PROMPT') or ''
    if prompt:
        if prompt not in QUESTIONS:
            raise ValueError('PROMPT must be color, shape or position')
        row[0] = QUESTIONS[prompt]
    return row
