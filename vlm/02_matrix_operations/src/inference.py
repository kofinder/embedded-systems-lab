from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

a=[[1,2],[3,4]]; b=[[2,0],[1,2]]
emit(flat(mm(a,b))+[cos(a[0],a[1])])
