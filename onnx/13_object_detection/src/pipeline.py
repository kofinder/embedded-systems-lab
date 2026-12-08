"""Pure preprocessing/postprocessing; no model or runtime dependencies."""
from dataclasses import dataclass
from pathlib import Path
import csv
import math
import cv2
import numpy as np

SIZE, CLASSES, CANDIDATES = 640, 80, 8400
INPUT_SHAPE = (1, 3, SIZE, SIZE)
OUTPUT_SHAPE = (1, 4 + CLASSES, CANDIDATES)

@dataclass(frozen=True)
class Geometry:
    width: int
    height: int
    sx: float
    sy: float
    left: int
    top: int

@dataclass(frozen=True)
class Detection:
    cls: int
    score: float
    box: tuple[float, float, float, float]
    candidate: int

def preprocess(bgr):
    if bgr is None or bgr.ndim != 3 or bgr.shape[2] != 3 or bgr.dtype != np.uint8 or not bgr.size:
        raise ValueError('Expected nonempty uint8 BGR image')
    h, w = bgr.shape[:2]
    r = min(SIZE / w, SIZE / h)
    nw, nh = max(1, math.floor(w*r + .5)), max(1, math.floor(h*r + .5))
    left, top = (SIZE-nw)//2, (SIZE-nh)//2
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LINEAR_EXACT)
    canvas = cv2.copyMakeBorder(resized, top, SIZE-nh-top, left, SIZE-nw-left,
                                cv2.BORDER_CONSTANT, value=(114,114,114))
    x = np.ascontiguousarray(canvas.transpose(2,0,1)[None], dtype=np.float32) / np.float32(255)
    return x, Geometry(w,h,nw/w,nh/h,left,top)

def read_image(path):
    image = cv2.imread(str(path), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    if image is None:
        raise ValueError(f'Cannot decode image: {path}')
    return image

def iou(a,b):
    inter = max(0.,min(a[2],b[2])-max(a[0],b[0])) * max(0.,min(a[3],b[3])-max(a[1],b[1]))
    union = (a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union>0 else 0.

def nms(items, threshold=.45):
    kept=[]
    for item in sorted(items,key=lambda d:(-d.score,d.candidate)):
        if not any(item.cls==k.cls and iou(item.box,k.box)>threshold for k in kept):
            kept.append(item)
    return kept

def decode(raw, g, confidence=.25, overlap=.45, max_det=300):
    if raw.shape != OUTPUT_SHAPE or raw.dtype != np.float32 or not np.isfinite(raw).all():
        raise ValueError('Expected finite FLOAT32 [1,84,8400]')
    if not (0 <= confidence <= 1 and 0 <= overlap <= 1 and max_det>0):
        raise ValueError('Invalid thresholds')
    scores = raw[0,4:,:]
    if scores.min() < -1e-5 or scores.max() > 1+1e-5:
        raise ValueError('Expected already activated class scores')
    classes = scores.argmax(axis=0)
    best = scores[classes,np.arange(CANDIDATES)]
    items=[]
    for j in np.flatnonzero(best>=confidence):
        cx,cy,w,h = map(float,raw[0,:4,j])
        if w<=0 or h<=0: continue
        items.append(Detection(int(classes[j]),float(best[j]),(cx-w/2,cy-h/2,cx+w/2,cy+h/2),int(j)))
    result=[]
    for d in nms(items,overlap):
        x1,y1,x2,y2=d.box
        box=(max(0.,min(g.width,(x1-g.left)/g.sx)),max(0.,min(g.height,(y1-g.top)/g.sy)),
             max(0.,min(g.width,(x2-g.left)/g.sx)),max(0.,min(g.height,(y2-g.top)/g.sy)))
        if box[2]>box[0] and box[3]>box[1]:
            result.append(Detection(d.cls,d.score,box,d.candidate))
            if len(result)==max_det: break
    return result

def save_results(image, detections, labels, directory, tag):
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True)
    canvas=image.copy()
    with (directory/f'{tag}.csv').open('w',newline='') as f:
        writer=csv.writer(f); writer.writerow(['candidate','class_id','score','x1','y1','x2','y2'])
        for d in detections:
            writer.writerow([d.candidate,d.cls,d.score,*d.box])
            x1,y1,x2,y2=map(lambda v: int(v+.5),d.box)
            x1,x2=min(image.shape[1]-1,x1),min(image.shape[1]-1,x2)
            y1,y2=min(image.shape[0]-1,y1),min(image.shape[0]-1,y2)
            cv2.rectangle(canvas,(x1,y1),(x2,y2),(0,200,0),2)
            cv2.putText(canvas,f'{labels[d.cls]} {d.score:.2f}',(x1,max(15,y1-5)),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,200,0),1,cv2.LINE_AA)
    if not cv2.imwrite(str(directory/f'{tag}.png'),canvas): raise IOError('Cannot save image')

def verify_raw(actual, expected):
    if actual.shape!=OUTPUT_SHAPE or expected.shape!=OUTPUT_SHAPE or actual.dtype!=np.float32 or not np.isfinite(actual).all() or not np.isfinite(expected).all():
        raise ValueError('Invalid raw output for comparison')
    np.testing.assert_allclose(actual[:,:4],expected[:,:4],rtol=1e-3,atol=.05)
    np.testing.assert_allclose(actual[:,4:],expected[:,4:],rtol=1e-3,atol=2e-4)
