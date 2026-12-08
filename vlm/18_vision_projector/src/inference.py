from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

z=mm([[1,2],[3,4]],[[1,0,1],[0,1,-1]])
emit([v+b for row in z for v,b in zip(row,[.1,.2,.3])])
