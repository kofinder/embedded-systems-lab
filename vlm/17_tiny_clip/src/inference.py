from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

a=[[1,0],[0,1]]; b=[[2,1],[1,2]]; s=[[cos(i,j)*2 for j in b] for i in a]
loss=-sum(math.log(sm(s[i])[i])+math.log(sm([r[i] for r in s])[i]) for i in range(2))/4
emit(flat(s)+[loss])
