from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

rgb=[[255,0,0],[0,255,0],[0,0,255],[255,255,255]]
emit([dot(p,[.299,.587,.114]) for p in rgb])
