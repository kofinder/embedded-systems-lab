import math, random
from coursekit.io import csv_rows
rng=random.Random(91);n=16;angles=[rng.uniform(-0.3,0.3) for _ in range(n)];vel=[0.0]*n;rows=[]
for step in range(200):
    rewards=[]
    for i in range(n):
        torque=-6.0*angles[i]-2.0*vel[i]
        vel[i]+=(-9.81*math.sin(angles[i])+torque)*0.01
        angles[i]+=vel[i]*0.01
        rewards.append(1.0-angles[i]**2-0.005*torque**2)
    rows.append({'step':step,'mean_reward':sum(rewards)/n,'max_abs_angle':max(map(abs,angles))})
csv_rows('12_parallel_envs','batch_metrics.csv',rows)
print('Parallel environments:',n)
