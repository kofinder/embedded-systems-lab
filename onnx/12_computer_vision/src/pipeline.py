"""Shared Python preprocessing and postprocessing; no torch or ORT required."""
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'model' / 'computer_vision.onnx'
SAMPLE = ROOT / 'data' / 'sample.png'
ART = ROOT / 'build' / 'vision_artifacts'
MEAN = np.array([.485, .456, .406], dtype=np.float32)
STD = np.array([.229, .224, .225], dtype=np.float32)
SHAPE = (1, 3, 224, 224)


def preprocess(path):
    bgr = cv2.imread(str(path), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    if bgr is None or bgr.size == 0:
        raise ValueError(f'Cannot decode image: {path}')
    h, w = bgr.shape[:2]
    # Short edge 256, preserve aspect ratio; integer floor, then center crop.
    rh, rw = h * 256 // min(h, w), w * 256 // min(h, w)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(rgb, (rw, rh), interpolation=cv2.INTER_LINEAR_EXACT)
    # Floor-centered crop: identical rule in both languages.
    top, left = (rh - 224) // 2, (rw - 224) // 2
    crop = resized[top:top+224, left:left+224]
    normalized = (crop.astype(np.float32) / np.float32(255) - MEAN) / STD
    x = np.ascontiguousarray(normalized.transpose(2, 0, 1)[None])
    assert x.shape == SHAPE and x.dtype == np.float32
    return bgr, crop, x


def probabilities(logits):
    v = np.asarray(logits, dtype=np.float64)
    if v.shape != (1, 1000) or not np.isfinite(v).all():
        raise ValueError('Expected finite [1,1000] logits')
    e = np.exp(v[0] - v.max())
    return e / e.sum()


def top5(logits):
    p = probabilities(logits)
    return [(int(i), float(p[i])) for i in np.argsort(-p, kind='stable')[:5]]


def annotate(crop, results, labels, path):
    # Display exactly the model crop, not an unrelated uncropped region.
    bgr = cv2.cvtColor(crop, cv2.COLOR_RGB2BGR)
    canvas = cv2.copyMakeBorder(cv2.resize(bgr, (448, 448)), 0, 150, 0, 240,
                                cv2.BORDER_CONSTANT, value=(25, 25, 25))
    cv2.putText(canvas, 'MobileNetV3-Small | Top-5', (12, 475),
                cv2.FONT_HERSHEY_SIMPLEX, .65, (255,255,255), 1, cv2.LINE_AA)
    for j, (i, p) in enumerate(results):
        cv2.putText(canvas, f'{j+1}. {labels[i]}: {p*100:.2f}%', (12, 500+21*j),
                    cv2.FONT_HERSHEY_SIMPLEX, .5, (235,235,235), 1, cv2.LINE_AA)
    if not cv2.imwrite(str(path), canvas):
        raise OSError(f'Cannot write {path}')
