from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

p=[[1,0,2,1],[0,1,1,2]]; z=mm(p,[[1,0,0],[0,1,0],[0,0,1],[1,1,0]])
x=[[0,1,0]]+[[v+.1*(i+1)*(j+1) for j,v in enumerate(row)] for i,row in enumerate(z)]
emit(mm([block(x)[0]],[[1,0],[0,1],[1,-1]])[0])
