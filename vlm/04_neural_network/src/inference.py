from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

w=b=0.
for _ in range(20):
 e=2*w+b-5; w-=.1*e*2; b-=.1*e
emit([w,b,2*w+b])
