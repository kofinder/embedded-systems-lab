from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

x=list(range(16)); p=[[x[(i+u)*4+j+v] for u in range(2) for v in range(2)] for i in (0,2) for j in (0,2)]
emit(flat(mm(p,[[1,0],[0,1],[1,0],[0,1]])))
