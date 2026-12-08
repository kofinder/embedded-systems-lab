from pathlib import Path
import cv2
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
SIZE = 518
MEAN = np.array([.485,.456,.406], np.float32)
STD = np.array([.229,.224,.225], np.float32)

def preprocess(image):
    if image is None or image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8 or not image.size:
        raise ValueError('Expected nonempty uint8 BGR image')
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, (SIZE,SIZE), interpolation=cv2.INTER_CUBIC)
    return np.ascontiguousarray(((rgb.astype(np.float32)/255-MEAN)/STD).transpose(2,0,1)[None])

def validate_depth(depth):
    if depth.shape != (1,SIZE,SIZE) or depth.dtype != np.float32 or not np.isfinite(depth).all():
        raise ValueError('Invalid depth output')
    return depth[0]

def visualize(depth, width, height):
    d = cv2.resize(validate_depth(depth), (width,height), interpolation=cv2.INTER_LINEAR)
    lo, hi = float(d.min()), float(d.max())
    gray = np.zeros(d.shape,np.uint8) if hi == lo else np.rint(np.clip((d.astype(np.float64)-lo)/(hi-lo),0,1)*255).astype(np.uint8)
    return cv2.applyColorMap(gray,cv2.COLORMAP_TURBO)

def project_metric(u,v,z,fx,fy,cx,cy):
    """Metric optical-axis depth only; never pass relative model scores."""
    if not np.isfinite([u,v,z,fx,fy,cx,cy]).all() or min(z,fx,fy)<=0:
        raise ValueError('Invalid metric geometry')
    return ((u-cx)*z/fx,(v-cy)*z/fy,z)

def read_image(path):
    image=cv2.imread(str(path))
    if image is None: raise ValueError(f'Cannot read {path}')
    return image

def save_result(folder, tag, image, raw):
    validate_depth(raw)
    raw.astype('<f4').tofile(folder/f'{tag}.f32')
    if not cv2.imwrite(str(folder/f'{tag}.png'),visualize(raw,image.shape[1],image.shape[0])):
        raise OSError('Could not save visualization')
