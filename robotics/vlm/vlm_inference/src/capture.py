import argparse
from pathlib import Path
import cv2
parser=argparse.ArgumentParser(); parser.add_argument('--device',type=int,default=0); parser.add_argument('--output',type=Path,required=True)
a=parser.parse_args(); cap=cv2.VideoCapture(a.device)
try:
    if not cap.isOpened(): raise RuntimeError('Could not open camera')
    ok,frame=cap.read()
    if not ok or not cv2.imwrite(str(a.output),frame): raise RuntimeError('Could not save image')
    print(a.output.resolve())
finally: cap.release()
