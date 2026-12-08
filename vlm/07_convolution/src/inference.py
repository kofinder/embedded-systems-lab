from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

x=[[1,2,3],[4,5,6],[7,8,9]]; k=[[1,0],[0,-1]]
y=[sum(x[i+u][j+v]*k[u][v] for u in range(2) for v in range(2)) for i in range(2) for j in range(2)]
emit(y+[max(y)])
