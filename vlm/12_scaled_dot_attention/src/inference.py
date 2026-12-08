from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

q=[[1,0],[0,1]]; k=[[1,1],[0,1]]; v=[[2,3],[4,5]]
emit(flat(att(q,k,v)))
