from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

x=[[1,2,0],[2,0,1]]
emit(flat(block(x)))
