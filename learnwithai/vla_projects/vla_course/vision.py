"""Tiny, dependency-free RGB camera and color-component detector for VLA study.

Synthetic color objects are deliberately simple. This is NOT a general object detector.
"""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

W, H = 80, 60
BG = (16, 18, 25)
COLORS = {'red': (245, 45, 45), 'green': (45, 215, 70), 'blue': (40, 90, 245)}

@dataclass(frozen=True)
class Thing:
    name: str
    color: str
    x: int
    y: int
    radius: int = 6
    shape: str = 'circle'

@dataclass(frozen=True)
class Detection:
    color: str
    x0: int
    y0: int
    x1: int
    y1: int
    area: int

    @property
    def cx(self): return (self.x0 + self.x1) / 2
    @property
    def cy(self): return (self.y0 + self.y1) / 2
    @property
    def width(self): return self.x1 - self.x0 + 1
    @property
    def height(self): return self.y1 - self.y0 + 1
    @property
    def fill(self): return self.area / (self.width * self.height)
    @property
    def shape(self): return 'circle' if self.fill < .88 else 'rectangle'
    def to_dict(self):
        return {'color': self.color, 'bbox': [self.x0, self.y0, self.x1, self.y1],
                'center': [self.cx, self.cy], 'area_px': self.area,
                'shape': self.shape, 'fill_ratio': round(self.fill, 3)}


def default_things():
    return [Thing('red_ball', 'red', 18, 20, 6), Thing('blue_box', 'blue', 57, 19, 7, 'rectangle'),
            Thing('green_ball', 'green', 44, 44, 5)]


def blank(w=W, h=H):
    return [[BG for _ in range(w)] for _ in range(h)]


def render(things: Iterable[Thing], w=W, h=H):
    frame = blank(w, h)
    for t in things:
        for y in range(max(0, t.y-t.radius), min(h, t.y+t.radius+1)):
            for x in range(max(0, t.x-t.radius), min(w, t.x+t.radius+1)):
                if t.shape == 'rectangle' or (x-t.x)**2+(y-t.y)**2 <= t.radius**2:
                    frame[y][x] = COLORS[t.color]
    return frame


def save_ppm(path, frame):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    h = len(frame); w = len(frame[0])
    payload = bytes(c for row in frame for pixel in row for c in pixel)
    path.write_bytes(f'P6\n{w} {h}\n255\n'.encode() + payload)
    return path


def load_ppm(path):
    raw = Path(path).read_bytes()
    try:
        magic, dims, maxval, payload = raw.split(b'\n', 3)
        w, h = map(int, dims.split())
        if magic != b'P6' or maxval != b'255' or len(payload) != w*h*3:
            raise ValueError('Invalid P6 8-bit RGB image')
    except (ValueError, IndexError) as e:
        raise ValueError(f'Unsupported PPM format: {e}') from e
    return [[tuple(payload[(y*w+x)*3:(y*w+x)*3+3]) for x in range(w)] for y in range(h)]


def mask(frame, color):
    rgb = COLORS[color]
    return [[int(pixel == rgb) for pixel in row] for row in frame]


def save_pgm(path, m):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    h = len(m); w = len(m[0]); p.write_bytes(f'P5\n{w} {h}\n255\n'.encode() + bytes(255*v for row in m for v in row))
    return p


def detect(frame, min_pixels=12):
    """Connected components of exact palette values. Not robust to lighting/noise."""
    h = len(frame); w = len(frame[0]); seen = set(); out = []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or frame[y][x] not in COLORS.values(): continue
            color = next(c for c, rgb in COLORS.items() if rgb == frame[y][x])
            rgb = COLORS[color]; queue = deque([(x, y)]); seen.add((x, y))
            xs = []; ys = []
            while queue:
                px, py = queue.popleft(); xs.append(px); ys.append(py)
                for nx, ny in ((px+1,py),(px-1,py),(px,py+1),(px,py-1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx,ny) not in seen and frame[ny][nx] == rgb:
                        seen.add((nx,ny)); queue.append((nx,ny))
            if len(xs) >= min_pixels:
                out.append(Detection(color,min(xs),min(ys),max(xs),max(ys),len(xs)))
    return sorted(out, key=lambda d: (d.color, d.cx))


def box_overlay(frame, detections):
    f = [row.copy() for row in frame]
    for d in detections:
        for x in range(d.x0, d.x1+1):
            f[d.y0][x]=(250,240,20); f[d.y1][x]=(250,240,20)
        for y in range(d.y0,d.y1+1):
            f[y][d.x0]=(250,240,20); f[y][d.x1]=(250,240,20)
    return f
