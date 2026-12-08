import random
from coursekit.io import json_file
rng=random.Random(7);n=7;Q=[[0.0,0.0] for _ in range(n)];alpha=0.2;gamma=0.95
for ep in range(600):
    state=0
    for t in range(30):
        action=rng.randrange(2) if rng.random()<0.15 else int(Q[state][1]>Q[state][0])
        next_state=max(0,min(n-1,state+(-1 if action==0 else 1)))
        reward=1.0 if next_state==n-1 else -0.02
        Q[state][action]+=alpha*(reward+gamma*max(Q[next_state])-Q[state][action])
        state=next_state
        if state==n-1:break
policy=['left' if x[0]>x[1] else 'right' for x in Q[:-1]]
assert policy[0]=='right'
json_file('08_q_learning','q_table.json',{'q_table':Q,'policy':policy})
print('Greedy policy:',policy)
