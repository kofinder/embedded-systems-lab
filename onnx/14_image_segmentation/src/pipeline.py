"""Pure preprocessing/postprocessing; no model or runtime dependencies."""
from dataclasses import dataclass
from pathlib import Path
import csv
import math
import cv2
import numpy as np

SIZE, CLASSES, CANDIDATES = 640, 80, 8400
INPUT_SHAPE = (1, 3, SIZE, SIZE)
MASKS, P = 32, 160
OUTPUT_SHAPE = (1, 4 + CLASSES + MASKS, CANDIDATES)
PROTO_SHAPE = (1, MASKS, P, P)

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
        raise ValueError('Expected finite FLOAT32 [1,116,8400]')
    if not (0 <= confidence <= 1 and 0 <= overlap <= 1 and max_det>0):
        raise ValueError('Invalid thresholds')
    scores = raw[0,4:4+CLASSES,:]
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

def validate_proto(proto):
    if proto.shape != PROTO_SHAPE or proto.dtype != np.float32 or not np.isfinite(proto).all():
        raise ValueError('Expected finite FLOAT32 [1,32,160,160]')


def reconstruct(raw, proto, d, g):
    """Direct bilinear sampling of prototype logits at original pixel centers.

    Crop in original coordinates; strict logit > 0 (sigmoid > .5).
    This explicit educational convention is not a bitwise clone of Ultralytics.
    """
    coeff = raw[0, 4+CLASSES:, d.candidate].astype(np.float64)
    logits = coeff @ proto[0].reshape(MASKS, -1).astype(np.float64)
    logits = logits.reshape(P, P)
    x1,y1,x2,y2 = d.box
    l,t = max(0, math.ceil(x1-.5)), max(0, math.ceil(y1-.5))
    r,b = min(g.width, math.ceil(x2-.5)), min(g.height, math.ceil(y2-.5))
    mask = np.zeros((g.height,g.width),np.uint8)
    if l>=r or t>=b: return mask
    def axis(start,stop,scale,pad):
        q = np.clip(((np.arange(start,stop)+.5)*scale+pad)*P/SIZE-.5,0,P-1)
        lo = np.floor(q).astype(int)
        return lo,np.minimum(lo+1,P-1),q-lo
    ix,jx,fx=axis(l,r,g.sx,g.left); iy,jy,fy=axis(t,b,g.sy,g.top)
    a=logits[np.ix_(iy,ix)]*(1-fx)+logits[np.ix_(iy,jx)]*fx
    z=logits[np.ix_(jy,ix)]*(1-fx)+logits[np.ix_(jy,jx)]*fx
    mask[t:b,l:r]=((a*(1-fy[:,None])+z*fy[:,None])>0).astype(np.uint8)*255
    return mask


def mask_iou(a,b):
    a,b=a!=0,b!=0
    union=np.count_nonzero(a|b)
    return np.count_nonzero(a&b)/union if union else 1.0


def save_results(image, detections, raw, proto, g, labels, directory, tag):
    validate_proto(proto)
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True)
    masks=directory/(tag+'_masks'); masks.mkdir(exist_ok=True)
    for old in masks.glob('mask_*.png'): old.unlink()
    canvas=image.copy()
    with (directory/f'{tag}.csv').open('w',newline='') as f:
        writer=csv.writer(f); writer.writerow(['candidate','class_id','score','x1','y1','x2','y2','mask_pixels','mask_file'])
        for d in detections:
            mask=reconstruct(raw,proto,d,g)
            filename=f'mask_{d.candidate}.png'
            if not cv2.imwrite(str(masks/filename),mask): raise IOError('Cannot save mask')
            color=np.array([40+(d.cls*53)%180,60+(d.cls*97)%160,50+(d.cls*31)%180],np.float64)
            sel=mask!=0; canvas[sel]=np.floor(.55*canvas[sel]+.45*color+.5).astype(np.uint8)
            writer.writerow([d.candidate,d.cls,d.score,*d.box,int(sel.sum()),filename])
        for d in detections:
            x1,y1,x2,y2=map(lambda v:int(v+.5),d.box)
            x1,x2=min(image.shape[1]-1,x1),min(image.shape[1]-1,x2)
            y1,y2=min(image.shape[0]-1,y1),min(image.shape[0]-1,y2)
            cv2.rectangle(canvas,(x1,y1),(x2,y2),(0,200,0),2)
            cv2.putText(canvas,f'{labels[d.cls]} {d.score:.2f}',(x1,max(15,y1-5)),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,200,0),1,cv2.LINE_AA)
    if not cv2.imwrite(str(directory/f'{tag}.png'),canvas): raise IOError('Cannot save image')


def verify_raw(actual, expected, proto, expected_proto):
    for a in (actual,expected):
        if a.shape!=OUTPUT_SHAPE or a.dtype!=np.float32 or not np.isfinite(a).all(): raise ValueError('Invalid prediction output')
    validate_proto(proto); validate_proto(expected_proto)
    np.testing.assert_allclose(actual[:,:4],expected[:,:4],rtol=1e-3,atol=.05)
    np.testing.assert_allclose(actual[:,4:],expected[:,4:],rtol=1e-3,atol=2e-3)
    np.testing.assert_allclose(proto,expected_proto,rtol=1e-3,atol=2e-3)


def ports(session):
    inputs,outputs=session.get_inputs(),session.get_outputs()
    if len(inputs)!=1 or len(outputs)!=2 or tuple(inputs[0].shape)!=INPUT_SHAPE or inputs[0].type!='tensor(float)': raise ValueError('Wrong input/output interface')
    found={tuple(p.shape):p.name for p in outputs if p.type=='tensor(float)'}
    if set(found)!={OUTPUT_SHAPE,PROTO_SHAPE}: raise ValueError('Wrong segmentation output interface')
    return inputs[0].name,[found[OUTPUT_SHAPE],found[PROTO_SHAPE]]
