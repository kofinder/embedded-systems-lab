from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

x=[[1,2],[3,4],[5,6]]
h=[att([[p[j]] for p in x],[[p[j]] for p in x],[[p[j]] for p in x],True) for j in range(2)]
emit([h[j][i][0] for i in range(3) for j in range(2)])
