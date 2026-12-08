from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

e=[[1,0,0],[0,1,0],[0,0,1]]; ids=[0]
for _ in range(3):
 h=block([e[t] for t in ids],True)[-1]; logits=mm([h],[[0,2,1],[1,0,2],[2,1,0]])[0]; ids.append(max(range(3),key=lambda i:logits[i]))
emit(ids)
