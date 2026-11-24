import random, statistics
from coursekit.io import csv_rows
rng=random.Random(42);mean=0.2;std=0.4;rows=[]
for k in range(1000):
    raw=rng.gauss(mean,std)
    action=max(-1.0,min(1.0,raw))
    rows.append({'step':k,'raw':raw,'safe_action':action})
assert all(-1.0<=r['safe_action']<=1.0 for r in rows)
csv_rows('06_gaussian_exploration','actions.csv',rows)
print('Empirical mean:',round(statistics.mean(r['raw'] for r in rows),3))
