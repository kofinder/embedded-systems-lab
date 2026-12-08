from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"common"))
from fundamentals import emit

x = list(range(1,7))

y= [x[i*3+j] for j in range(3) for i in range(2)]

emit([x[4],*y])
