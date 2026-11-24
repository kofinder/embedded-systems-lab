import random
from coursekit.io import json_file
rng=random.Random(7);episodes=[]
for ep in range(10):
    angle=0.05; steps=0; terminal=False
    for step in range(80):
        angle+=rng.uniform(-0.07,0.07);steps+=1
        if abs(angle)>0.3:terminal=True;break
    episodes.append({'episode':ep,'steps':steps,'terminated':terminal,'truncated':not terminal})
assert all(e['terminated']!=e['truncated'] for e in episodes)
json_file('05_episode_lifecycle','episodes.json',episodes)
print('Termination count:',sum(e['terminated'] for e in episodes))
