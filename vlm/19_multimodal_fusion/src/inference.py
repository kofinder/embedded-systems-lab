from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

v=[[1,0],[0,2]]; t=[[1,1]]; x=v+t
emit(att(x,x,x,True)[-1]+att(t,t,t,True)[-1])
