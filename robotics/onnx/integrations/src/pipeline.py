"""Application-side contract; no ONNX Runtime dependency."""
import csv
from dataclasses import dataclass
from pathlib import Path
import numpy as np

HEADER = ['frame', 'actual_j1_deg', 'actual_j2_deg', 'actual_j3_deg',
          'target_j1_deg', 'target_j2_deg', 'target_j3_deg']

@dataclass(frozen=True)
class Frame:
    id: int
    actual: tuple
    target: tuple

def load_frames(path: Path):
    with path.open(newline='') as f:
        reader = csv.reader(f)
        if next(reader, None) != HEADER:
            raise ValueError('Unexpected CSV header / joint order')
        frames = []
        for row in reader:
            if len(row) != 7:
                raise ValueError('Expected frame id and six measurements')
            values = tuple(float(v) for v in row[1:])
            frames.append(Frame(int(row[0]), values[:3], values[3:]))
        if not frames:
            raise ValueError('No frames')
        return frames

def preprocess(frame):
    raw = np.asarray([frame.actual, frame.target], dtype=np.float64)
    if raw.shape != (2, 3) or not np.isfinite(raw).all() or np.any(np.abs(raw) > 180):
        raise ValueError('Invalid simulated angle measurement')
    return np.ascontiguousarray(((raw[0] - raw[1]) / 10.0).reshape(1, 3), dtype=np.float32)

def reference(x):
    # Independent scalar arithmetic rather than reusing ONNX operations.
    a, b, c = (abs(float(v)) for v in x[0])
    return (np.array([[.25*a + .5*b + .25*c]], dtype=np.float32),
            np.array([[max(a, b, c)]], dtype=np.float32))

def postprocess(outputs):
    if len(outputs) != 2:
        raise RuntimeError('Expected score and peak')
    for a in outputs:
        if a.shape != (1, 1) or a.dtype != np.float32 or not np.isfinite(a).all():
            raise RuntimeError('Invalid output tensor')
    score, peak = (float(a[0, 0]) for a in outputs)
    if not (0 <= score <= peak + 1e-5 and 0 <= peak <= 36 + 1e-5):
        raise RuntimeError('Output outside diagnostic contract')
    return score, peak, 'WARNING' if peak >= 1.0 else 'NOMINAL'
