from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

x=[255,0,0,0,255,0,0,0,255,255,255,255]
emit([x[((i//2)*2+j//2)*3+c]/255 for c in range(3) for i in range(4) for j in range(4)])
