from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

e=[[0,0],[1,2],[3,4]]; ids=[2,1,2]
emit([e[t][j]+(math.sin(p) if j==0 else math.cos(p)) for p,t in enumerate(ids) for j in range(2)])
