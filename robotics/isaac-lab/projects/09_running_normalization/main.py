import math,random
from coursekit.io import json_file
rng=random.Random(10);count=0;mean=0.0;M2=0.0
for _ in range(1000):
    obs=rng.gauss(2.0,0.5)
    count+=1;d=obs-mean;mean+=d/count;M2+=d*(obs-mean)
variance=M2/(count-1);z=(2.5-mean)/math.sqrt(variance+1e-8)
assert 0.15<variance<0.4
json_file('09_running_normalization','statistics.json',{'n':count,'mean':mean,'std':math.sqrt(variance),'example_z':z})
print('Mean,std,z:',round(mean,3),round(math.sqrt(variance),3),round(z,3))
