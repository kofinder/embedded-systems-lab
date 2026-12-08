from coursekit.io import csv_rows
clip=0.2;advantages=[1.2,-0.5,0.8];ratios=[0.6,1.15,1.6];rows=[]
for ratio,adv in zip(ratios,advantages):
    clipped=max(1-clip,min(1+clip,ratio))
    plain=ratio*adv;bounded=clipped*adv
    objective=min(plain,bounded)
    rows.append({'probability_ratio':ratio,'advantage':adv,'raw':plain,'clipped':bounded,'ppo_objective':objective})
assert len(rows)==3
csv_rows('13_ppo_clip_objective','ppo_terms.csv',rows)
print(rows)
