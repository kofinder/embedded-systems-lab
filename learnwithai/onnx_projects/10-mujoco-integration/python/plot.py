from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parents[1]
a=np.loadtxt(p/"trajectory.csv",delimiter=",",skiprows=1)
for i,label in [(1,"position"),(2,"velocity"),(3,"control")]: plt.plot(a[:,0],a[:,i],label=label)
plt.xlabel("Time (s)");plt.legend();plt.grid();plt.savefig(p/"trajectory.png",dpi=150)
