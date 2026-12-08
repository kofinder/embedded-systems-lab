from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

x=[-1,0,2]
emit([max(0,v) for v in x]+[1/(1+math.exp(-v)) for v in x]+[v*(1+math.erf(v/math.sqrt(2)))/2 for v in x]+sm(x))
