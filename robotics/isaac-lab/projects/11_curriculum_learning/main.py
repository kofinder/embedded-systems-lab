import random
from coursekit.io import csv_rows
rng=random.Random(12);level=0;rows=[]
for epoch in range(20):
    # Toy success model: harder targets reduce success frequency.
    success=sum(rng.random()<(0.9-0.14*level) for _ in range(30))/30.0
    if success>=0.75:level=min(4,level+1)
    elif success<0.35:level=max(0,level-1)
    rows.append({'epoch':epoch,'success_rate':success,'difficulty_level':level,'target_distance_m':0.1+0.1*level})
assert all(0<=r['difficulty_level']<=4 for r in rows)
csv_rows('11_curriculum_learning','curriculum.csv',rows)
print('Final level:',level)
