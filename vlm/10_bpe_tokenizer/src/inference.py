from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

s=list('banana'); counts={}
for a,b in zip(s,s[1:]): counts[a,b]=counts.get((a,b),0)+1
pair=min(counts,key=lambda p:(-counts[p],p)); y=[]; i=0
while i<len(s):
 if tuple(s[i:i+2])==pair: y.append(s[i]+s[i+1]); i+=2
 else: y.append(s[i]); i+=1
emit([len(t) for t in y])
