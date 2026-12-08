from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import *

v={'<unk>':0,'<bos>':1,'<eos>':2,'robot':3,'sees':4,'cat':5}
emit([1]+[v.get(t,0) for t in 'robot sees dog cat'.split()]+[2])
