import random,json
from coursekit.io import out
rng=random.Random(1);p=out('15_rollout_buffer','rollout.jsonl')
with p.open('w',encoding='utf-8') as handle:
    for ep in range(3):
        pos=0.0
        for t in range(15):
            observation=[pos,0.4-pos]
            action=max(-0.2,min(0.2,0.2*(0.4-pos)+rng.uniform(-0.02,0.02)))
            new_pos=pos+action
            reward=-abs(0.4-new_pos)
            rec={'episode':ep,'step':t,'obs':observation,'action':[action],
                 'reward':reward,'next_obs':[new_pos,0.4-new_pos],
                 'terminated':abs(0.4-new_pos)<0.01,'truncated':t==14}
            handle.write(json.dumps(rec)+'\n');pos=new_pos
            if rec['terminated']:break
print('Wrote',p)
records=[json.loads(line) for line in p.read_text().splitlines()]
assert records and all('next_obs' in x for x in records)
